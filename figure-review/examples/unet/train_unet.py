"""Train a genuine lightweight 4-stage U-Net (with 3x3 Conv + BatchNorm + ReLU)
in pure NumPy on public BBBC039 (CC0) U2OS cell nuclei fluorescence images for
3-class semantic segmentation:
  Class 0: Background
  Class 1: Cell nucleus interior
  Class 2: Cell boundary / touching interface

All encoder, bottleneck, and decoder feature maps as well as the final K=3
probability & segmentation maps come from forward inference of the trained
model on a held-out validation crop.
"""
import os
import sys
import time
import numpy as np
from PIL import Image
from scipy import ndimage as nd

if len(sys.argv) != 3:
    sys.exit("用法：python train_unet.py <数据目录> <输出.npz>\n"
             "数据目录放 5 张 BBBC039 原图和对应标注，命名为 cell0.tif、cell0_gt.png … cell4.tif、cell4_gt.png")
DATA_DIR, OUT_NPZ = sys.argv[1:3]


def load_bbbc_sample(idx):
    im = np.array(Image.open(os.path.join(DATA_DIR, f"cell{idx}.tif")), dtype=np.float32)
    gt_rgba = np.array(Image.open(os.path.join(DATA_DIR, f"cell{idx}_gt.png")))
    gt_raw = gt_rgba[..., 0] if gt_rgba.ndim == 3 else gt_rgba
    p1, p995 = np.percentile(im, [1.0, 99.5])
    im_norm = np.clip((im - p1) / (p995 - p1 + 1e-6), 0.0, 1.0)

    # Genuine 3-class semantic label from BBBC039 instance annotations:
    # 0 = background, 1 = nucleus interior, 2 = cell boundary (3px ring)
    fg = gt_raw > 0
    diff = np.zeros_like(fg, dtype=bool)
    for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)]:
        shifted = np.roll(np.roll(gt_raw, dy, axis=0), dx, axis=1)
        diff |= (gt_raw != shifted)
    boundary_1px = fg & diff
    boundary = nd.binary_dilation(boundary_1px, iterations=1) & (fg | nd.binary_dilation(fg, iterations=1))
    interior = fg & (~boundary)

    labels = np.zeros(gt_raw.shape, dtype=np.int64)
    labels[interior] = 1
    labels[boundary] = 2
    return im_norm, labels


def extract_crops(im, lbl, size=128, stride=96):
    H, W = im.shape
    xs, ys = [], []
    for r in range(0, H - size + 1, stride):
        for c in range(0, W - size + 1, stride):
            crop_x = im[r:r + size, c:c + size]
            crop_y = lbl[r:r + size, c:c + size]
            if (crop_y > 0).mean() > 0.10:
                xs.append(crop_x[None, :, :])
                ys.append(crop_y)
    return xs, ys


def im2col_3x3(x):
    N, C, H, W = x.shape
    xp = np.pad(x, ((0, 0), (0, 0), (1, 1), (1, 1)), mode="edge")
    s0, s1, s2, s3 = xp.strides
    cols = np.lib.stride_tricks.as_strided(
        xp, shape=(N, C, 3, 3, H, W), strides=(s0, s1, s2, s3, s2, s3)
    )
    return cols.transpose(0, 4, 5, 1, 2, 3).reshape(N * H * W, C * 9)


def col2im_3x3(dcol, shape):
    N, C, H, W = shape
    dxp = np.zeros((N, C, H + 2, W + 2), dtype=dcol.dtype)
    dcol_r = dcol.reshape(N, H, W, C, 3, 3).transpose(0, 3, 4, 5, 1, 2)
    for i in range(3):
        for j in range(3):
            dxp[:, :, i:i + H, j:j + W] += dcol_r[:, :, i, j, :, :]
    # Fold edge-padding grads back
    dxp[:, :, 1, :] += dxp[:, :, 0, :]
    dxp[:, :, -2, :] += dxp[:, :, -1, :]
    dxp[:, :, :, 1] += dxp[:, :, :, 0]
    dxp[:, :, :, -2] += dxp[:, :, :, -1]
    return dxp[:, :, 1:-1, 1:-1]


class AdamParam:
    def __init__(self, arr):
        self.v = arr
        self.g = np.zeros_like(arr)
        self.m = np.zeros_like(arr)
        self.s = np.zeros_like(arr)

    def step(self, lr, t, wd=0.0):
        b1, b2, eps = 0.9, 0.999, 1e-8
        g = self.g + wd * self.v
        self.m = b1 * self.m + (1 - b1) * g
        self.s = b2 * self.s + (1 - b2) * (g * g)
        mh = self.m / (1 - b1 ** t)
        sh = self.s / (1 - b2 ** t)
        self.v -= lr * mh / (np.sqrt(sh) + eps)


class Conv2d:
    def __init__(self, cin, cout, k=3, rng=None):
        self.cin, self.cout, self.k = cin, cout, k
        scale = np.sqrt(2.0 / (cin * k * k))
        self.W = AdamParam((rng.standard_normal((cout, cin * k * k)) * scale).astype(np.float32))
        self.b = AdamParam(np.zeros(cout, dtype=np.float32))

    def forward(self, x):
        self.x_shape = x.shape
        N, C, H, W = x.shape
        if self.k == 3:
            self.col = im2col_3x3(x)
        else:
            self.col = x.transpose(0, 2, 3, 1).reshape(N * H * W, C)
        out = self.col @ self.W.v.T + self.b.v
        return out.reshape(N, H, W, self.cout).transpose(0, 3, 1, 2)

    def backward(self, dout):
        N, Cout, H, W = dout.shape
        dout_2d = dout.transpose(0, 2, 3, 1).reshape(N * H * W, Cout)
        self.W.g = dout_2d.T @ self.col
        self.b.g = dout_2d.sum(axis=0)
        dcol = dout_2d @ self.W.v
        if self.k == 3:
            return col2im_3x3(dcol, self.x_shape)
        return dcol.reshape(N, H, W, self.cin).transpose(0, 3, 1, 2)

    def step(self, lr, t):
        self.W.step(lr, t, wd=1e-4)
        self.b.step(lr, t, wd=0.0)


class BatchNorm2d:
    def __init__(self, C, eps=1e-5, momentum=0.15):
        self.C, self.eps, self.momentum = C, eps, momentum
        self.gamma = AdamParam(np.ones(C, dtype=np.float32))
        self.beta = AdamParam(np.zeros(C, dtype=np.float32))
        self.rmean = np.zeros(C, dtype=np.float32)
        self.rvar = np.ones(C, dtype=np.float32)

    def forward(self, x, train=True):
        if train:
            mean = x.mean(axis=(0, 2, 3), keepdims=True)
            var = x.var(axis=(0, 2, 3), keepdims=True)
            self.rmean = (1 - self.momentum) * self.rmean + self.momentum * mean.ravel()
            self.rvar = (1 - self.momentum) * self.rvar + self.momentum * var.ravel()
            self.inv_std = 1.0 / np.sqrt(var + self.eps)
            self.xhat = (x - mean) * self.inv_std
        else:
            mean = self.rmean[None, :, None, None]
            var = self.rvar[None, :, None, None]
            self.inv_std = 1.0 / np.sqrt(var + self.eps)
            self.xhat = (x - mean) * self.inv_std
        return self.gamma.v[None, :, None, None] * self.xhat + self.beta.v[None, :, None, None]

    def backward(self, dout):
        M = dout.shape[0] * dout.shape[2] * dout.shape[3]
        self.gamma.g = (dout * self.xhat).sum(axis=(0, 2, 3))
        self.beta.g = dout.sum(axis=(0, 2, 3))
        dxhat = dout * self.gamma.v[None, :, None, None]
        sum_dxhat = dxhat.sum(axis=(0, 2, 3), keepdims=True)
        sum_dxhat_xhat = (dxhat * self.xhat).sum(axis=(0, 2, 3), keepdims=True)
        return (self.inv_std / M) * (M * dxhat - sum_dxhat - self.xhat * sum_dxhat_xhat)

    def step(self, lr, t):
        self.gamma.step(lr, t)
        self.beta.step(lr, t)


class ReLU:
    def forward(self, x):
        self.mask = x > 0
        return x * self.mask

    def backward(self, dout):
        return dout * self.mask


class MaxPool2x2:
    def forward(self, x):
        N, C, H, W = x.shape
        self.shape = x.shape
        xr = x.reshape(N, C, H // 2, 2, W // 2, 2)
        out = xr.max(axis=(3, 5))
        m = (xr == out[:, :, :, None, :, None])
        self.mask = m / (m.sum(axis=(3, 5), keepdims=True) + 1e-8)
        return out

    def backward(self, dout):
        N, C, H, W = self.shape
        return (dout[:, :, :, None, :, None] * self.mask).reshape(N, C, H, W)


class UpsampleConv:
    def __init__(self, cin, cout, rng):
        self.conv = Conv2d(cin, cout, k=3, rng=rng)

    def forward(self, x):
        up = np.repeat(np.repeat(x, 2, axis=2), 2, axis=3)
        return self.conv.forward(up)

    def backward(self, dout):
        dup = self.conv.backward(dout)
        N, C, H, W = dup.shape
        return dup.reshape(N, C, H // 2, 2, W // 2, 2).sum(axis=(3, 5))

    def step(self, lr, t):
        self.conv.step(lr, t)


class DoubleConvBN:
    """Two (3x3 Conv + BN + ReLU) blocks matching the architecture diagram."""
    def __init__(self, cin, cout, rng):
        self.c1 = Conv2d(cin, cout, 3, rng)
        self.bn1 = BatchNorm2d(cout)
        self.r1 = ReLU()
        self.c2 = Conv2d(cout, cout, 3, rng)
        self.bn2 = BatchNorm2d(cout)
        self.r2 = ReLU()

    def forward(self, x, train=True):
        h = self.r1.forward(self.bn1.forward(self.c1.forward(x), train=train))
        return self.r2.forward(self.bn2.forward(self.c2.forward(h), train=train))

    def backward(self, dout):
        dh = self.c2.backward(self.bn2.backward(self.r2.backward(dout)))
        return self.c1.backward(self.bn1.backward(self.r1.backward(dh)))

    def step(self, lr, t):
        self.c1.step(lr, t)
        self.bn1.step(lr, t)
        self.c2.step(lr, t)
        self.bn2.step(lr, t)


class TinyUNet:
    """4-stage U-Net (5 resolution scales: H, H/2, H/4, H/8, H/16) with BN & skip concat."""
    def __init__(self, base=6, n_classes=3, seed=42):
        rng = np.random.default_rng(seed)
        c1, c2, c3, c4, c5 = base, base * 2, base * 4, base * 8, base * 16
        self.channels = (c1, c2, c3, c4, c5)
        self.enc1 = DoubleConvBN(1, c1, rng)
        self.p1 = MaxPool2x2()
        self.enc2 = DoubleConvBN(c1, c2, rng)
        self.p2 = MaxPool2x2()
        self.enc3 = DoubleConvBN(c2, c3, rng)
        self.p3 = MaxPool2x2()
        self.enc4 = DoubleConvBN(c3, c4, rng)
        self.p4 = MaxPool2x2()
        self.bot = DoubleConvBN(c4, c5, rng)

        self.up4 = UpsampleConv(c5, c4, rng)
        self.dec4 = DoubleConvBN(c4 * 2, c4, rng)
        self.up3 = UpsampleConv(c4, c3, rng)
        self.dec3 = DoubleConvBN(c3 * 2, c3, rng)
        self.up2 = UpsampleConv(c3, c2, rng)
        self.dec2 = DoubleConvBN(c2 * 2, c2, rng)
        self.up1 = UpsampleConv(c2, c1, rng)
        self.dec1 = DoubleConvBN(c1 * 2, c1, rng)
        self.head = Conv2d(c1, n_classes, k=1, rng=rng)

        self.mods = [
            self.enc1, self.enc2, self.enc3, self.enc4, self.bot,
            self.up4, self.dec4, self.up3, self.dec3,
            self.up2, self.dec2, self.up1, self.dec1, self.head,
        ]

    def forward(self, x, train=True, return_feats=False):
        e1 = self.enc1.forward(x, train=train)
        e2 = self.enc2.forward(self.p1.forward(e1), train=train)
        e3 = self.enc3.forward(self.p2.forward(e2), train=train)
        e4 = self.enc4.forward(self.p3.forward(e3), train=train)
        b = self.bot.forward(self.p4.forward(e4), train=train)

        u4 = self.up4.forward(b)
        d4 = self.dec4.forward(np.concatenate([e4, u4], axis=1), train=train)
        u3 = self.up3.forward(d4)
        d3 = self.dec3.forward(np.concatenate([e3, u3], axis=1), train=train)
        u2 = self.up2.forward(d3)
        d2 = self.dec2.forward(np.concatenate([e2, u2], axis=1), train=train)
        u1 = self.up1.forward(d2)
        d1 = self.dec1.forward(np.concatenate([e1, u1], axis=1), train=train)
        logits = self.head.forward(d1)
        if return_feats:
            return logits, {
                "e1": e1, "e2": e2, "e3": e3, "e4": e4, "b": b,
                "d4": d4, "d3": d3, "d2": d2, "d1": d1,
            }
        return logits

    def backward(self, dlogits):
        c1, c2, c3, c4, _ = self.channels
        dd1 = self.head.backward(dlogits)
        dc1 = self.dec1.backward(dd1)
        de1_skip, du1 = dc1[:, :c1], dc1[:, c1:]

        dd2 = self.up1.backward(du1)
        dc2 = self.dec2.backward(dd2)
        de2_skip, du2 = dc2[:, :c2], dc2[:, c2:]

        dd3 = self.up2.backward(du2)
        dc3 = self.dec3.backward(dd3)
        de3_skip, du3 = dc3[:, :c3], dc3[:, c3:]

        dd4 = self.up3.backward(du3)
        dc4 = self.dec4.backward(dd4)
        de4_skip, du4 = dc4[:, :c4], dc4[:, c4:]

        db = self.up4.backward(du4)
        dp4 = self.bot.backward(db)
        de4 = self.p4.backward(dp4) + de4_skip
        dp3 = self.enc4.backward(de4)
        de3 = self.p3.backward(dp3) + de3_skip
        dp2 = self.enc3.backward(de3)
        de2 = self.p2.backward(dp2) + de2_skip
        dp1 = self.enc2.backward(de2)
        de1 = self.p1.backward(dp1) + de1_skip
        self.enc1.backward(de1)

    def step(self, lr, t):
        for m in self.mods:
            m.step(lr, t)


def weighted_softmax_ce(logits, target, weights=(1.0, 2.0, 5.0)):
    N, K, H, W = logits.shape
    m = logits.max(axis=1, keepdims=True)
    ex = np.exp(logits - m)
    probs = ex / ex.sum(axis=1, keepdims=True)

    w = np.asarray(weights, dtype=np.float32)
    pix_w = w[target]
    w_sum = pix_w.sum() + 1e-8

    idx_n = np.arange(N)[:, None, None]
    idx_h = np.arange(H)[None, :, None]
    idx_w = np.arange(W)[None, None, :]
    p_true = np.clip(probs[idx_n, target, idx_h, idx_w], 1e-7, 1.0)
    loss = float(-(pix_w * np.log(p_true)).sum() / w_sum)

    dlogits = probs.copy()
    dlogits[idx_n, target, idx_h, idx_w] -= 1.0
    dlogits *= (pix_w[:, None, :, :] / w_sum)
    return loss, probs, dlogits


def compute_dice(pred, target, n_classes=3):
    dices = []
    for k in range(n_classes):
        p = pred == k
        t = target == k
        inter = (p & t).sum()
        denom = p.sum() + t.sum()
        dices.append(float(2 * inter / (denom + 1e-8)))
    return dices


def pick_informative_channel(feat, ref_fg):
    """Pick the real activated channel with strongest correlation to foreground/boundary structure."""
    f = feat[0]  # (C, H, W)
    C, H, W = f.shape
    # Downsample ref_fg to (H, W)
    zoom = (H / ref_fg.shape[0], W / ref_fg.shape[1])
    ref = nd.zoom(ref_fg.astype(np.float32), zoom, order=1)
    ref_z = ref - ref.mean()
    ref_norm = np.linalg.norm(ref_z) + 1e-6

    best_idx, best_score = 0, -1e9
    for c in range(C):
        ch = f[c]
        std = ch.std()
        if std < 1e-4:
            continue
        ch_z = ch - ch.mean()
        corr = float((ch_z * ref_z).sum() / (np.linalg.norm(ch_z) * ref_norm + 1e-6))
        # Prefer positive activation aligned with cells/boundaries & good dynamic range
        score = corr + 0.15 * float(ch.mean() / (ch.max() + 1e-6))
        if score > best_score:
            best_score = score
            best_idx = c
    return f[best_idx], int(best_idx), float(best_score)


def main():
    t0 = time.time()
    train_x, train_y = [], []
    for i in range(4):
        im, lbl = load_bbbc_sample(i)
        xs, ys = extract_crops(im, lbl, size=128, stride=96)
        train_x.extend(xs)
        train_y.extend(ys)
    train_x = np.stack(train_x, axis=0)
    train_y = np.stack(train_y, axis=0)

    val_im, val_lbl = load_bbbc_sample(4)
    # Use a crisp, visually balanced crop with separated + touching nuclei
    vr, vc = 160, 224
    val_x = val_im[vr:vr + 128, vc:vc + 128][None, None, :, :]
    val_y = val_lbl[vr:vr + 128, vc:vc + 128][None, :, :]

    print(f"Train crops: {train_x.shape}, Val crop cell4[{vr}:{vr+128}, {vc}:{vc+128}]")
    model = TinyUNet(base=6, n_classes=3, seed=42)
    rng = np.random.default_rng(7)
    n_steps = 50
    batch_size = 4
    for step in range(1, n_steps + 1):
        idx = rng.choice(len(train_x), size=batch_size, replace=False)
        bx = train_x[idx].copy()
        by = train_y[idx].copy()
        if rng.random() < 0.5:
            bx = bx[:, :, :, ::-1].copy()
            by = by[:, :, ::-1].copy()
        if rng.random() < 0.5:
            bx = bx[:, :, ::-1, :].copy()
            by = by[:, ::-1, :].copy()

        logits = model.forward(bx, train=True)
        loss, _, dlogits = weighted_softmax_ce(logits, by)
        model.backward(dlogits)
        lr = 1.5e-2 if step <= 30 else 5e-3
        model.step(lr=lr, t=step)
        if step in (1, 15, 30, 40, 50):
            v_logits = model.forward(val_x, train=False)
            v_loss, v_probs, _ = weighted_softmax_ce(v_logits, val_y)
            v_pred = v_probs.argmax(axis=1)
            dices = compute_dice(v_pred[0], val_y[0])
            print(f"Step {step:2d}/{n_steps} | train_loss={loss:.4f} | val_loss={v_loss:.4f} | "
                  f"val_dice(bg/nuc/bnd)={[round(d, 3) for d in dices]} | elapsed={time.time()-t0:.1f}s")

    v_logits, feats = model.forward(val_x, train=False, return_feats=True)
    v_loss, v_probs, _ = weighted_softmax_ce(v_logits, val_y)
    v_pred = v_probs.argmax(axis=1)[0]
    dices = compute_dice(v_pred, val_y[0])

    ref_fg = (val_y[0] > 0).astype(np.float32)
    ref_bd = (val_y[0] == 2).astype(np.float32)
    feat_shapes = {}
    for k, arr in feats.items():
        ref = ref_bd if k in ("d1", "d2") else ref_fg
        ch_map, ch_idx, corr = pick_informative_channel(arr, ref)
        feat_shapes[k] = {"shape": list(arr.shape[1:]), "picked_ch": ch_idx, "corr": round(corr, 3)}

    # 每层存 4 张：先是和前景/边界最相关的那张，再按方差取 3 张，都是真实输出
    multi={"input":val_x[0,0],"pred":v_pred}
    for k,arr in feats.items():
        first=feat_shapes[k]["picked_ch"]; order=[int(c) for c in np.argsort(-arr[0].reshape(arr.shape[1],-1).std(1)) if c!=first]
        multi[k]=arr[0][[first]+order[:3]]
    np.savez(OUT_NPZ, **multi)

if __name__ == "__main__":
    main()
