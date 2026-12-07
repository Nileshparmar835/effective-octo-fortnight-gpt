from stage3d import *

skin = "FFC18C"
hair = "402637"
coal = "211F32"
coat = "EF5423"
cream = "FFF4CE"


def max_rig(
    s, t, origin, yaw, look, hands, walk=0, question=0, smile=0, talk=0, tilt=0
):
    R = rot(0, yaw)
    O = np.array(origin)
    body = lambda x, y, z: O + R @ V(x, y, z)
    pulse = 0.018 * sin(3 * t) + 0.045 * walk * abs(sin(t * 6))
    for d in [-1, 1]:
        shift = d * walk * sin(t * 6)
        lift = max(0, walk * d * cos(t * 6)) * 0.17
        hip = body(0.144 * d, 0.92 + pulse, 0)
        knee = body(0.18 * d, 0.53 + lift, 0.15 * shift + 0.09)
        ankle = body(0.19 * d, 0.16 + lift, 0.38 * shift)
        s.path([hip, knee, ankle], 0.112, "283857")
        s.box(ankle + R @ V(0, -0.054, 0.067), (0.263, 0.14, 0.46), cream, R)
        s.ball(ankle + R @ V(0, 0.012, 0.061), (0.137, 0.113, 0.224), "177F89", R)
        for j in range(2):
            s.box(
                ankle + R @ V(0, 0.106, 0.08 + j * 0.056),
                (0.16, 0.021, 0.028),
                cream,
                R,
            )
        s.ball((ankle[0], 0.008, ankle[2]), (0.275, 0.009, 0.32), "996747")
    s.ball(body(0, 1.24 + pulse, 0), (0.367, 0.516, 0.292), coat, R)
    s.box(body(0, 0.948 + pulse, 0), (0.65, 0.165, 0.49), "BD3B23", R)
    s.ball(body(0, 1.64 + pulse, -0.087), (0.43, 0.196, 0.35), "B63524", R)
    s.cyl(body(0, 1.697 + pulse, 0), 0.17, 0.25, skin, R)
    for d, H in zip([-1, 1], hands):
        a = body(0.31 * d, 1.515 + pulse, 0)
        h = np.array(H)
        mid = (a + h) / 2
        elbow = mid + R @ V(
            d * 0.127, -max(0.066, 0.325 - 0.26 * np.linalg.norm(h - a)), -0.052
        )
        wrist = mix(elbow, h, 0.81)
        s.path([a, elbow, wrist], 0.126, coat)
        s.ball(a, 0.127, coat)
        s.rod(wrist, mix(elbow, h, 0.93), 0.124, "B73825")
        s.ball(h, (0.114, 0.123, 0.117), skin)
        s.ball(h + V(0.036 * d, 0.09, 0.035), 0.062, skin)
        s.path(
            [
                body(0.112 * d, 1.643 + pulse, 0.213),
                body(0.088 * d, 1.38 + pulse, 0.29),
            ],
            0.013,
            cream,
        )
        s.ball(body(0.088 * d, 1.372 + pulse, 0.289), 0.026, cream)
    s.ball(body(0, 1.1 + pulse, 0.224), (0.218, 0.12, 0.061), "D9441D", R)
    A = rot(0.05 + 0.085 * sin(t * 2.1), look, tilt)
    center = body(0, 2.115 + pulse, 0.02)

    def head(x, y, z):
        return center + A @ V(x, y, z)

    def B(x, y, z, r, c):
        s.ball(head(x, y, z), r, c, A)

    B(0, 0.08, -0.074, (0.561, 0.566, 0.488), hair)
    B(0, 0, 0, (0.525, 0.528, 0.479), skin)
    B(0, 0.412, -0.015, (0.556, 0.307, 0.49), hair)
    for j in range(7):
        x = (j - 3) * 0.141
        B(
            x,
            0.45 + 0.083 * sin(j * 0.88),
            0.29 - 0.68 * x * x,
            (0.165, 0.18 + 0.042 * cos(j), 0.193),
            "512E36" if j % 2 else hair,
        )
    for j in range(3):
        B(-0.32 + j * 0.16, 0.37 + j * 0.055, 0.362, (0.122, 0.164, 0.11), hair)
    blink = 1 - 0.97 * exp(-(((t % 3.15 - 2.24) / 0.063) ** 2))
    for d in (-1, 1):
        B(0.5 * d, -0.035, 0, (0.103, 0.137, 0.085), skin)
        B(0.544 * d, -0.04, 0.062, (0.044, 0.076, 0.023), "DB795A")
        B(0.464 * d, 0.205, 0.095, (0.068, 0.193, 0.16), hair)
        B(0.308 * d, -0.128, 0.376, (0.083, 0.042, 0.022), "F39376")
        x = 0.193 * d
        y = 0.042
        B(x, y, 0.436, (0.123, 0.152 * blink, 0.056), "FFFCED")
        B(x + 0.018, y, 0.484, (0.075, 0.101 * blink, 0.036), coal)
        B(x + 0.037, y + 0.041 * blink, 0.517, (0.022, 0.025 * blink, 0.012), "FFFFFF")
        s.ball(
            head(x, 0.227 + 0.063 * question * (1 if d == 1 else 0.18), 0.403),
            (0.114, 0.027, 0.031),
            hair,
            A @ rot(0, 0, d * (-0.12 + 0.3 * question)),
        )
    B(0, -0.065, 0.474, (0.068, 0.053, 0.056), "EF986F")
    if talk > 0.04 or question > 0.35:
        B(
            0,
            -0.212,
            0.438,
            (0.062 + 0.043 * smile, 0.021 + 0.069 * talk + 0.013 * question, 0.023),
            coal,
        )
        if talk > 0.4:
            B(0, -0.23 - 0.025 * talk, 0.458, (0.043, 0.019, 0.013), "FC807A")
    else:
        s.path(
            [
                head(x, -0.217 + (1.5 + 1.3 * smile) * x * x, 0.435 - x * x)
                for x in np.linspace(-0.115, 0.115, 8)
            ],
            0.011,
            coal,
        )
