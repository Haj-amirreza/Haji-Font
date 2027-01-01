"""Original 9:16 contour animation. No system-installed fonts or TeX."""

import manim as m

m.config.frame_height = 16
m.config.frame_width = 9
m.config.pixel_height = 1280
m.config.pixel_width = 720
m.config.frame_rate = 30


class Five(m.Scene):
    def construct(self):
        black = "#12131C"
        self.camera.background_color = black
        colors = ["#FFAC42", "#F5E9D1", "#84CBFF", "#FF8057", "#BAFF57"]

        def word(i, width, y=0):
            return (
                m.SVGMobject(f"build/paths/{i}.svg").set_width(width).move_to([0, y, 0])
            )

        grid = m.NumberPlane(
            x_range=(-5, 5),
            y_range=(-8, 8),
            background_line_style={
                "stroke_color": "#B4C8FF",
                "stroke_opacity": 0.1,
                "stroke_width": 1,
            },
            axis_config={"stroke_opacity": 0},
        )
        self.add(grid)
        heading = word(7, 3.8, 5.6)
        self.play(m.FadeIn(heading, shift=m.UP * 0.2), run_time=0.45)
        previous = None
        for i, c in enumerate(colors):
            mark = word(i, 7.3)
            rail = m.VGroup(
                *[
                    m.Line(
                        [-3.5 + j * 1.45, -5.7, 0],
                        [-2.35 + j * 1.45, -5.7, 0],
                        stroke_width=7,
                        color=col if j <= i else "#41434B",
                    )
                    for j, col in enumerate(colors)
                ]
            )
            if i == 0:
                self.add(rail)
            else:
                self.remove(previous)
                self.add(rail)
            previous = rail
            outline = mark.copy().set_fill(opacity=0).set_stroke(c, width=2)
            self.play(
                m.Create(outline, lag_ratio=0.28), run_time=1.6 if i == 0 else 0.7
            )
            self.play(m.FadeIn(mark.set_fill(c)), m.FadeOut(outline), run_time=0.32)
            self.wait(0.58)
            self.play(m.FadeOut(mark, shift=0.25 * m.UP), run_time=0.25)
        self.play(
            m.FadeOut(heading), m.FadeOut(previous), m.FadeOut(grid), run_time=0.3
        )
        self.play(
            m.FadeIn(word(5, 7)),
            m.FadeIn(word(6, 3, -2.2).set_fill(colors[0])),
            run_time=0.5,
        )
        self.wait(1.2)
