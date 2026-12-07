"""Reuse the cafe and can geometry with localized overlays."""

from episodes.drops.scenes import shot as cafe_shot


def shot(s, key, p, t, talk):
    return cafe_shot(
        s,
        key,
        p,
        t,
        talk,
        labels={
            "SEALED. STILL WET?": "BAND CAN, PHIR BHI GEELA?",
            "Look closer…": "Zara paas se dekho…",
            "COLD": "THANDA",
            "Watch them merge": "Boondein mil gayi!",
            "Cold metal": "Thanda metal",
            "Magnified view": "Zoom karke dekho",
        },
    )
