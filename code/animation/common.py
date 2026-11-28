from manim import *
import numpy as np

S = 8.0
config.pixel_width = 1080
config.pixel_height = 1080
config.frame_width = S
config.frame_height = S
config.frame_rate = 30
BG = "#05060f"
config.background_color = BG

# one colour code across the whole series
PROTON, NEUTRON, ELECTRON = "#ff5a5f", "#c3cad6", "#5ab0ff"
PHOTON, DM, GAS, BARYON = "#ffe066", "#9b6bff", "#ff7eb6", "#ff9f43"
RAD, MATTER, LAMBDA = "#ffd166", "#9b6bff", "#2ec4b6"
GAL, STAR, AXIS, GRID = "#e8f4ff", "#fff1c1", "#5b647a", "#1d2336"


def rgba(a):
    if a.shape[-1] == 4:
        return a
    return np.concatenate([a, np.full(a.shape[:-1] + (1,), 255, np.uint8)], axis=-1)


def img(arr, size=S, center=ORIGIN):
    m = ImageMobject(rgba(np.ascontiguousarray(arr)))
    m.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
    return m.set_height(size).move_to(center)


def frame_player(scene, frames, run_time, size=S, center=ORIGIN, start=0, stop=None, rate=linear, extra=()):
    """Play a stack of RGB(A) frames as an ImageMobject; returns the mobject (left on screen)."""
    stop = len(frames) - 1 if stop is None else stop
    m = img(frames[start], size, center)
    k = ValueTracker(start)
    m.add_updater(lambda mm: setattr(mm, "pixel_array", rgba(np.ascontiguousarray(frames[int(round(k.get_value()))]))))
    scene.add(m)
    scene.play(k.animate.set_value(stop), *extra, run_time=run_time, rate_func=rate)
    m.clear_updaters()
    return m


def glow(color=STAR, r=0.06, layers=((3.0, 0.08), (1.8, 0.22), (1.0, 1.0))):
    return VGroup(*[Circle(radius=r * f, stroke_width=0, fill_color=color, fill_opacity=o) for f, o in layers])


def galaxy(color=GAL, r=0.07, angle=0.0, ell=0.55):
    g = VGroup(*[Ellipse(width=2 * r * f, height=2 * r * f * ell, stroke_width=0, fill_color=color, fill_opacity=o)
                 for f, o in [(2.6, 0.10), (1.6, 0.30), (1.0, 0.95)]])
    return g.rotate(angle)


def mini_axes(w, h, center, color=AXIS):
    """Text-free axes: two lines with small ticks."""
    o = center + np.array([-w / 2, -h / 2, 0])
    g = VGroup(Line(o, o + RIGHT * w, color=color, stroke_width=2),
               Line(o, o + UP * h, color=color, stroke_width=2))
    return g, o


def full(color, opacity):
    return Square(S * 1.02, stroke_width=0, fill_color=color, fill_opacity=opacity)
