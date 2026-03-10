"""
	Demonstrates drawing the bounding box of the Bezier curve

	The edges of the bounding box are gotten from
	comparing the Bezier Frame Points (the fixed points that 
	determine how curved the bezier curve is as well as where it starts
	and ends), and the local minima of both the X and Y
	components of the bezier curves (using first-order derivative)
	and solving for the variable 

	What is called Anchor Points can also be called Control Points
"""

import pygame as pg
from pygame.math import Vector2
import math 
import sys

class Point:
	def __init__(self, x: float, y: float, rad: int=10, col: tuple[int, int, int] = (255, 255, 255)):
		self.x, self.y = x, y
		self.radius = rad
		self.color = col

	def draw(self, surface, fill=4):
		return pg.draw.circle(surface, self.color, (self.x, self.y), self.radius, fill)

	def __repr__(self):
		return f"Point<X, Y>: {self.x}, {self.y}"

def hold_point(points: list[Point], g_rad: float):
	closest: Point | None = None
	mouse_held = pg.mouse.get_pressed()[0]
	white = (255,) * 3
	purple = (255, 0, 255)
	if mouse_held:
		m_pos: Vector2 = Vector2(pg.mouse.get_pos())
		closest = points[0]
		closestdp = (m_pos - Vector2(closest.x, closest.y)).length()
		for pidx in range(1, len(points)):
			p = points[pidx]
			dp = (m_pos - Vector2(p.x, p.y)).length()
			if min(dp, closestdp) == dp:
				closest = p
				closestdp = dp
		if closestdp < g_rad:
			closest.x = m_pos.x
			closest.y = m_pos.y
			closest.color = purple
			return True
	for point in points:
		if point == closest:
			continue
		point.color = white
	return False

class BezierBoundingBox:
	"""
		The local minima for the X and Y components 
		of the Bezier Curve exist where the derivatives
		change sign.

		The t values or roots of the first order derivatives
		are the values of interest.

		So, where P' is the derivative of P, P being the
		Bernstein Polynomial formula for Bezier Curve,

		For the Y-component of the first order derivative,
		where, solve for t where y = 0

		DO likewise for the X-component of the first order derivative.

		Now, to solve for t, express the first-order derivative in terms of t:
		P'(t) = (t ^ 2) * (-3P0 + 9P1 - 9P2 + 3P3) +
			t * (6P0 - 12P1 + 6P2) +
			-3P0 + 3P1

		Then get terms for the quadratic formula
		a = -3P0 + 9P1 - 9P2 3P3
		b = 6P0 - 12P1 + 6P2
		c = -3P0 + 3P1
	"""
	def __init__(self, appRef):
		self.app = appRef
		self.g_rad = 10
		mw, mh = self.app.swidth, self.app.sheight
		yoffu, yoffd = 100, 70
		xoffu, xoffd = 200, 170
		self.points = [
			Point(265, 212, self.g_rad),
			Point(449, 501, self.g_rad),
			Point(910, 65, self.g_rad),
			Point(781, 487, self.g_rad)
		]
		self.ln_col = (255, 255, 255)
		self.bz_col = (255, 255, 0)
		self.rd_col = (255, 255, 255)	#	road color

		self.bz_point = Point(0, 0)
		self.bz_line_path = []
		self.hold_flag = False
		self.time_step = 0.001
		self.find_bounds = True
		self.left_bound = Vector2()
		self.right_bound = Vector2()
		self.top_bound = Vector2()
		self.bottom_bound = Vector2()
		self.ponce = True

	def quadratic(self, a, b, c, sign=1):
		det = b**2 - 4 * a * c
		if (det < 0):
			return -1
		match sign:
			case 1:
				return (-b + math.sqrt(det)) / (2 * a)
			case -1:
				return (-b - math.sqrt(det)) / (2 * a)

	def solve_bezier_point(self, p0: Vector2, p1: Vector2,
		p2: Vector2, p3:Vector2, t:float) -> Vector2:
		return p0 * (-(t ** 3) + 3 * (t ** 2) - 3 * t + 1) +\
					p1 * ( 3 * (t ** 3) - 6 * (t ** 2) + 3 * t) +\
					p2 * (-3 * (t ** 3) + 3 * (t ** 2)) +\
					p3 * t ** 3

	def remap(self, t,
			a0:float, b0:float,
			a1:float, b1:float):
		"""
			Remaps a point from their coordinate
			to the target coordinate 0->1 
		
			a0 => current lower limit
			b0 => current upper limit
			a1 => target lower limit
			b1 => target upper limit
			t => value in current limit

			Doing `k = (t - a0) / (b0 - a0)`
			gives the current value's proportion from 0->1

			Then doing `k * (b1 - a1) + a1`
			applies that proportion to the new/target limits
			and `+ a1` ensures its starts from target limit's
			lower limit
		"""
		return (t - a0)/(b0 - a0) * (b1 - a1) + a1

	def calculate_bounding_box(self,
		p0: Vector2, p1: Vector2,
		p2: Vector2, p3:Vector2):
		#	find roots to determine bounding box
		"""
			The coordinate system of Pygame (inverted y-axis)
			does not affect the solutions!
			
			The anchor points' coordinate scale did not
			affect the result of finding the t roots from the
			second derivative formula.
			So no need to remap.
			Heck, remapping affected the final answer negatively
		"""

		# p0.x = self.remap(p0.x, 0, self.app.swidth, 0, 1)
		# p0.y = self.remap(p0.y, 0, self.app.sheight, 0, 1)
		
		# p1.x = self.remap(p1.x, 0, self.app.swidth, 0, 1)
		# p1.y = self.remap(p1.y, 0, self.app.sheight, 0, 1)
		
		# p2.x = self.remap(p2.x, 0, self.app.swidth, 0, 1)
		# p2.y = self.remap(p2.y, 0, self.app.sheight, 0, 1)

		# p3.x = self.remap(p3.x, 0, self.app.swidth, 0, 1)
		# p3.y = self.remap(p3.y, 0, self.app.sheight, 0, 1)
		
		if self.find_bounds:
			a = -3*p0 + 9*p1 - 9*p2 + 3*p3
			b = 6*p0 - 12*p1 + 6*p2
			c = -3*p0 + 3*p1

			#	the t value from the derivative of the x-component of the bezier curve
			tx0 = self.quadratic(a.x, b.x, c.x)
			#	the second t value from the derivative of the x-component
			tx1 = self.quadratic(a.x, b.x, c.x, sign=-1)
			#	the first t value from the derivative of the y-component
			ty0 = self.quadratic(a.y, b.y, c.y)
			#	the next t value from the derivative of the y-component
			ty1 = self.quadratic(a.y, b.y, c.y, sign=-1)

			#	determing bounding points
			#	it only considers the start and end Anchor Points
			start_ap = pg.Vector2(self.points[0].x, self.points[0].y)
			end_ap = pg.Vector2(self.points[-1].x, self.points[-1].y)
			points = [start_ap, end_ap]
			if tx0 >= 0 and tx0 <= 1:
				t = tx0
				points.append(self.solve_bezier_point(p0, p1, p2, p3, t))

			if tx1 >= 0 and tx1 <= 1:
				t = tx1
				points.append(self.solve_bezier_point(p0, p1, p2, p3, t))
					
			if ty0 >= 0 and ty0 <= 1:
				t = ty0
				points.append(self.solve_bezier_point(p0, p1, p2, p3, t))
					
			if ty1 >= 0 and ty1 <= 1:
				t = ty1
				points.append(self.solve_bezier_point(p0, p1, p2, p3, t))

			# print("Gotten Bezier Points: ", points)
			x_coordinates = []
			y_coordinates = []
			for p in points:
				if p == None:
					continue
				x_coordinates.append(p.x)
				y_coordinates.append(p.y)

			# got the points that indicated the bounds
			def find_point(v, ch):
				for p in points:
					if p == None:
						continue
					match ch:
						case 'x':
							if p.x == v:
								return p
						case 'y':
							if p.y == v:
								return p

			self.left_bound = find_point(min(x_coordinates), 'x')
			self.right_bound = find_point(max(x_coordinates), 'x')
			self.top_bound = find_point(min(y_coordinates) , 'y')
			self.bottom_bound = find_point(max(y_coordinates), 'y')			


			if self.ponce:
				print("Anchor Points: ", p0, p1, p2, p3)
				print("Chosen Points: ", points)
				print("Point Values A, B, C: ", a, b, c)
				print("TX0, TX1, TY0, TY1: ", tx0, tx1, ty0, ty1)
				#	draw bounding box
				width = self.right_bound.x - self.left_bound.x
				height = self.bottom_bound.y - self.top_bound.y
				print("Chosen X, Y | Left Bound.x, Top Bound.y", self.left_bound.x, self.top_bound.y)
				print("Chosen Width, Height: ", width, height)
				self.ponce = False



	def update(self):
		# t = math.sin(self.app.time) * 0.5 + 0.5
		t = 0.0
		self.bz_line_path.clear()
		p0 = Vector2(self.points[0].x, self.points[0].y)
		p1 = Vector2(self.points[1].x, self.points[1].y)
		p2 = Vector2(self.points[2].x, self.points[2].y)
		p3 = Vector2(self.points[3].x, self.points[3].y)
		while t < 1:
			t += self.time_step
			pt = Vector2(0, 0)
			pt = p0 * (-(t ** 3) + 3 * (t ** 2) - 3 * t + 1) +\
				p1 * ( 3 * (t ** 3) - 6 * (t ** 2) + 3 * t) +\
				p2 * (-3 * (t ** 3) + 3 * (t ** 2)) +\
				p3 * t ** 3
			self.bz_line_path.append((pt.x, pt.y))

		self.calculate_bounding_box(p0, p1, p2, p3)

	def draw(self):
		self.hold_flag = hold_point(self.points, self.g_rad)
		self.update()
		# if self.hold_flag:
			# print(self.points)
		# 	self.ponce = True
		# 	self.find_bounds = not self.find_bounds

		#	outer most points
		point_coords = []
		for idx, point in enumerate(self.points):
			point.draw(self.app.screen)
			point_coords.append((point.x, point.y))
		pg.draw.lines(self.app.screen, self.ln_col,
				False, point_coords, 2)

		#	draw bezier curve
		if len(self.bz_line_path) > 1:
			pg.draw.lines(self.app.screen, self.bz_col,
				False, self.bz_line_path, 4)

		#	draw bounding box
		width = self.right_bound.x - self.left_bound.x
		height = self.bottom_bound.y - self.top_bound.y
		x, y = self.left_bound.x, self.top_bound.y
		pg.draw.rect(self.app.screen, (109, 126, 12),
			pg.Rect(x, y, width, height), width=2)


class App:
	def __init__(self, title:str, width: int, height: int):
		self.swidth, self.sheight = width, height 
		self.screen = pg.display.set_mode((self.swidth, self.sheight))
		self.clock = pg.time.Clock()
		self.title = title
		self.time = 0

		self.demonstrations = [
			BezierBoundingBox(self)
		]

	def update(self):
		self.draw()
		pg.display.flip()
		pg.display.set_caption(f"{self.title} | fps: {self.clock.get_fps(): .1f}")
		self.clock.tick()
		self.time = pg.time.get_ticks() * 0.001


	def check_events(self):
		for e in pg.event.get():
			if e.type == pg.QUIT or (e.type == pg.KEYDOWN and e.key == pg.K_ESCAPE):
				pg.quit()
				sys.exit()

	def run(self):
		while True:
			self.check_events()
			self.update()

	def draw(self):
		self.screen.fill(pg.Color("black"))
		self.demonstrations[0].draw()


if __name__ == "__main__":
	App("Bounding Box of Bezier Curves", 1200, 675).run()