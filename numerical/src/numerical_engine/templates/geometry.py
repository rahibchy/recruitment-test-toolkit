from fractions import Fraction as F
from math import gcd

from ..drafting import Raw, template
from ..text import br, coef, num, plus

TOPIC = "Coordinate geometry"

# whole-number sides of right-angled triangles, longest side last
TRIPLES = ((3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (12, 16, 20), (7, 24, 25),
           (15, 20, 25), (10, 24, 26), (20, 21, 29), (18, 24, 30), (16, 30, 34), (24, 32, 40))


@template("line_x_for_y", TOPIC, "Easy", "Point on a line, from its slope and intercept")
def line_x_for_y(rng, d):
    m, c, x = rng.choice([2, 3, 4, 5, -2, -3]), rng.randrange(-8, 10), rng.randrange(-5, 9)
    if x == 0 or c == 0:
        return None
    y = m * x + c
    d.fix(m=m, c=c, y=y)
    return Raw(
        stem=[f"A line in the xy-plane has slope {num(m)} and y-intercept {num(c)}. What is the x-coordinate of the "
              f"point on the line whose y-coordinate is {num(y)}?"],
        answer=x, kind="int", negative_ok=True,
        wrong=[
            (F(y + c, m), "Adds the intercept instead of subtracting it."),
            (F(y, m), "Ignores the intercept."),
            (m * y + c, "Puts the y-value into the equation in place of x."),
            ((y - c) * m, "Multiplies by the slope instead of dividing."),
            (y - c, "Forgets to divide by the slope."),
        ],
        working=(f"The line is y = {coef(m, 'x')}{plus(c)}. With y = {num(y)}, "
                 f"x = ({num(y)} − {br(c)}) ÷ {br(m)} = {num(x)}."),
    )


@template("circle_area_diameter", TOPIC, "Medium", "Area of a circle, from the ends of a diameter")
def circle_area_diameter(rng, d):
    dx, dy, long = rng.choice([t for t in TRIPLES if t[2] % 2 == 0])
    if rng.random() < 0.5:
        dx, dy = dy, dx
    x1, y1 = rng.randrange(-12, 13), rng.randrange(-12, 13)
    x2, y2 = x1 + dx * rng.choice([1, -1]), y1 + dy * rng.choice([1, -1])
    d.fix(x1=x1, y1=y1, x2=x2, y2=y2)
    r = long // 2
    return Raw(
        stem=[f"In the xy-plane, the points ({num(x1)}, {num(y1)}) and ({num(x2)}, {num(y2)}) are the end points of a "
              f"diameter of a circle. What is the area of the circle?"],
        answer=r * r, kind="pi",
        wrong=[
            (long * long, "Uses the diameter instead of the radius."),
            (long, "Gives the circumference instead of the area."),
            (F(dx + dy, 2) ** 2, "Adds the coordinate differences instead of using the distance formula."),
            (2 * r * r, "Uses 2πr² instead of πr²."),
            (r, "Uses πr instead of πr²."),
            (F(dx * dy, 4), "Multiplies half of one coordinate difference by half of the other."),
            (F(max(dx, dy), 2) ** 2, "Takes the larger coordinate difference as the diameter."),
        ],
        working=(f"The coordinates differ by {dx} and {dy}. Diameter² = {dx}² + {dy}² = {num(long * long)}, so the "
                 f"diameter is {long} and the radius is {r}. Area = π × {r}² = {num(r * r)}π."),
    )


@template("triangle_intercepts", TOPIC, "Hard", "Perimeter of the triangle a line makes with the axes")
def triangle_intercepts(rng, d):
    x, y, long = rng.choice(TRIPLES)
    if rng.random() < 0.5:
        x, y = y, x
    xi, yi = x * rng.choice([1, -1]), y * rng.choice([1, -1])
    a, b, c = yi, xi, xi * yi              # the line through (xi, 0) and (0, yi)
    g = gcd(a, b, c)
    a, b, c = a // g, b // g, c // g
    if a < 0:
        a, b, c = -a, -b, -c
    d.fix(a=a, b=b, c=c)
    return Raw(
        stem=[f"What is the perimeter of the triangle formed by the line {coef(a, 'x')}{plus(b, 'y')} = {num(c)} and "
              f"the two coordinate axes?"],
        answer=x + y + long, kind="int",
        wrong=[
            (x + y, "Adds the two sides along the axes and forgets the third side."),
            (F(x * y, 2), "Gives the area instead of the perimeter."),
            (2 * (x + y), "Uses the perimeter of a rectangle."),
            (long, "Gives the length of the third side only."),
            (x + y + long * long, "Forgets to take the square root when finding the third side."),
            (x * y, "Multiplies the two sides along the axes."),
        ],
        working=(f"The line crosses the axes at ({num(xi)}, 0) and (0, {num(yi)}), so the sides along the axes are {x} "
                 f"and {y}. Third side² = {x}² + {y}² = {num(long * long)}, so the third side is {long}. "
                 f"Perimeter = {x} + {y} + {long} = {x + y + long}."),
    )
