# piano.py : the picture-house piano. Four notes, struck properly, and the game bends them into all the rest
import numpy as np, wave
SR = 44100; rng = np.random.default_rng(541)
def note(n, sec):
    f0 = 440 * 2 ** ((n - 69) / 12); t = np.arange(int(SR * sec)) / SR; B = 4e-4 * 2 ** ((n - 54) / 14); out = np.zeros((len(t), 2))
    for s, (cents, pan) in enumerate([(-6, .35), (2, .5), (9, .65)]): # three strings that no longer agree
        f = f0 * 2 ** (cents / 1200); y = np.zeros(len(t))
        for k in range(1, 26):
            fk = k * f * np.sqrt(1 + B * k * k)
            if fk > 9000: break
            a = abs(np.sin(np.pi * k / 7.6)) / k ** 1.05; d = (1.5 * (60 / n) ** 1.6) / (1 + .34 * k); y += a * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6.28)) * (.72 * np.exp(-t / d) + .28 * np.exp(-t / (d * 3.2)))
        out[:, 0] += y * (1 - pan); out[:, 1] += y * pan
    kn = rng.normal(size=len(t)) * np.exp(-t / .006); kn = np.convolve(kn, np.ones(9) / 9, 'same'); out += (kn * out.std() * 9)[:, None] # the felt has gone hard
    F = np.fft.rfftfreq(len(t), 1 / SR); H = 1 / (1 + (150 / np.maximum(F, 1)) ** 4) / (1 + (F / 4200) ** 4); H *= 1 + .8 * np.exp(-((F - 900) / 500) ** 2) # through one horn, at the back of a small hall
    out = np.stack([np.fft.irfft(np.fft.rfft(out[:, c]) * H, len(t)) for c in (0, 1)], 1); e = np.minimum(1, t / .0015); e *= np.minimum(1, (sec - t) / .12); out *= e[:, None]
    return out / np.abs(out).max() * .8
for n in (36, 54, 72, 90):
    x = (note(n, 2.2 if n < 60 else 1.6) * 32767).astype('<i2')
    with wave.open(f'Art/sound/piano{n}.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
    print(n, x.shape[0] / SR)
