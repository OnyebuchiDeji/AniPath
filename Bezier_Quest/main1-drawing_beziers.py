"""
	This script illustrates how to draw the bezier
	curves, including different methods for drawing
	the cubic bezier curves...
	that is, De Castelyau's Algorithm vs. Bernstein's Polynomial Method

	
	What is called Anchor Points can also be called Control Points
"""

import pygame as pg
from pygame.math import Vector2
import math 
import sys
import random as rnd

class Point:
	def __init__(self, x: float, y: float, rad: int=10, col: tuple[int, int, int] = (255, 255, 255)):
		self.x, self.y = x, y
		self.radius = rad
		self.color = col

	def draw(self, surface, fill=2):
		return pg.draw.circle(surface, self.color, (self.x, self.y), self.radius, fill)

class Lerp01Animated:
	"""
		Demonstrates lerping over a line with time
	"""
	def __init__(self, appRef, **params):
		self.app = appRef
		self.global_rad = params['global_rad']
		self.cols = [(255,) * 3, (0, 255, 0), (255, 0, 0), (0, 0, 255)]
		self.p1 = self.init_point()
		self.p2 = self.init_point()

	def init_point(self) -> Point:
		return Point(
			rnd.randint(0, self.app.swidth),
			rnd.randint(0, self.app.sheight),
			self.global_rad, self.cols[0]
			)

	def hold_point(self):
		"""
			Uses simple distance algorithm
			to get closest point to mouse cursor
			and set its position to the position
			of the mouse cursor.

			Of course, the mouse must hold unto the point
			when within the point's radies
		"""
		closest: Point | None = None
		mouse_held = pg.mouse.get_pressed()[0]
		if mouse_held:
			m_pos: Vector2 = Vector2(pg.mouse.get_pos())
			dp1 = (m_pos - Vector2(self.p1.x, self.p1.y)).length()
			dp2 = (m_pos - Vector2(self.p2.x, self.p2.y)).length()
			closest = min(dp1, dp2)
			if closest < self.global_rad:
				if closest == dp1:
					self.p1.x = m_pos.x
					self.p1.y = m_pos.y
					self.p1.color = self.cols[-1]
					self.p2.color = self.cols[0]
				else:
					self.p2.x = m_pos.x
					self.p2.y = m_pos.y
					self.p2.color = self.cols[-1]
					self.p1.color = self.cols[0]

	def update(self):
		self.hold_point()

	def draw(self, dt: float):
		"""
			Animates demonstration of normal
			lerping iterating with time.

			Could also find the nomalized vector
			P1->P2 == norm(P2 - P1) = dp12

			lp = P1 + t * dp12
		"""
		self.update()
		self.p1.draw(self.app.screen)
		self.p2.draw(self.app.screen)

		lp = Point(0, 0, self.global_rad, self.cols[2])

		# p1p2 = Vector2(self.p1.x, self.p1.y) - Vector2(self.p2.x, self.p2.y)
		# t = dt - math.floor(dt)	#	gives fractional value
		t = math.sin(dt) * 0.5 + 0.5# * p1p2.length()
		#--------------
		#	Lerp formula
		#	(1 - t) * a + b
		#	or
		#	a + (b - a) * t
		#--------------
		lp.x = self.p1.x + t * (self.p2.x - self.p1.x)
		lp.y = self.p1.y + t * (self.p2.y - self.p1.y)

		lp.draw(self.app.screen, fill=0)

def init_point(mxwidth: int, mxheight: int, rad: int = 10) -> Point:
	return Point(
		rnd.randint(0, mxwidth),
		rnd.randint(0, mxheight),
		rad, (255,) * 3
		)


def hold_point(p1: Point, p2: Point):
	closest: Point | None = None
	mouse_held = pg.mouse.get_pressed()[0]
	white = (255,) * 3
	purple = (255, 0, 255)
	if mouse_held:
		m_pos: Vector2 = Vector2(pg.mouse.get_pos())
		dp1 = (m_pos - Vector2(p1.x, p1.y)).length()
		dp2 = (m_pos - Vector2(p2.x, p2.y)).length()
		closest = min(dp1, dp2)
		if closest < p1.radius:
			if closest == dp1:
				p1.x = m_pos.x
				p1.y = m_pos.y
				p1.color = purple
				p2.color = white
				return True
			else:
				p2.x = m_pos.x
				p2.y = m_pos.y
				p2.color = purple
				p1.color = white
				return True
	p1.color = white
	p2.color = white
	return False


class LerpLine:
	def __init__(self, p1: Point, p2: Point):
		self.p1 = p1
		self.p2 = p2
		self.color = (255, ) * 3
		self.lp = Point(0, 0, 10, (0, 0, 255))
		self.hold_flag = False

	def draw_line(self, surface, thick=2):
		pg.draw.line(surface, self.color,
			(self.p1.x, self.p1.y), 
			(self.p2.x, self.p2.y), 2)

	def draw(self, surface, dt: float):
		self.hold_flag = hold_point(self.p1, self.p2)

		self.p1.draw(surface)
		self.p2.draw(surface)
		self.draw_line(surface)

		# t = dt - math.floor(dt)	#	gives fractional value
		t = math.sin(dt) * 0.5 + 0.5

		self.lp.x = self.p1.x + t * (self.p2.x - self.p1.x)
		self.lp.y = self.p1.y + t * (self.p2.y - self.p1.y)

		self.lp.draw(surface, fill=0)


class TwinLerpLinesAnimated:
	def __init__(self, appRef):
		self.app = appRef
		mw, mh = self.app.swidth, self.app.sheight
		self.llines = [
			LerpLine(
				init_point(mw, mh),
				init_point(mw, mh)
				),
			LerpLine(
				init_point(mw, mh),
				init_point(mw, mh)
				)
		]
		self.ll_col = pg.Color("blue")
		...

	def draw(self):
		for lline in self.llines:
			lline.draw(self.app.screen, self.app.time)
		#	draw line between lerp lines' lerp points
		pg.draw.line(self.app.screen, self.ll_col,
			(self.llines[0].lp.x, self.llines[0].lp.y),
			(self.llines[1].lp.x, self.llines[1].lp.y), 2
			)

class QuadraticBezier:
	"""
		Demonstrates a quadratic bezier curve
		by procedure
	"""
	def __init__(self, appRef):
		self.app = appRef
		mw, mh = self.app.swidth, self.app.sheight
		joint_point = mw / 2, mh / 2 - 50
		self.llines = [
			LerpLine(
				init_point(mw, mh),
				Point(joint_point[0], joint_point[1], 10, (255, )*3)
				),
			LerpLine(
				Point(joint_point[0], joint_point[1], 10, (255, )*3),
				init_point(mw, mh)
				)
		]
		self.ll_col = pg.Color("blue")
		#	list stores the bezier line's path
		#	it is cleared anytime a point is moved
		self.bz_line_path = []
		#	to control the length/appending of line paths
		#	for memory's sake
		self.max_length = 0
		...

	def draw(self):
		for lline in self.llines:
			lline.draw(self.app.screen, self.app.time)
			if lline.hold_flag:
				self.bz_line_path.clear()
				self.max_length = 0
		#	draw bezier line between lerp lines' lerp points
		pg.draw.line(self.app.screen, self.ll_col,
			(self.llines[0].lp.x, self.llines[0].lp.y),
			(self.llines[1].lp.x, self.llines[1].lp.y), 2
			)
		#	draw point on bezier line and use it to draw a path
		bzl = Point(0, 0, 5, (255, 255, 0))

		t = math.sin(self.app.time) * 0.5 + 0.5

		lp1 = self.llines[0].lp
		lp2 = self.llines[1].lp
		bzl.x = lp1.x + t * (lp2.x - lp1.x)
		bzl.y = lp1.y + t * (lp2.y - lp1.y)
		bzl.draw(self.app.screen)

		#	draw path
		if t <= 0.01:
			# self.bz_line_path.clear()
			if self.max_length == 0:
				self.max_length = len(self.bz_line_path)
		else:
			if self.max_length == 0:
				self.bz_line_path.append((bzl.x, bzl.y))
			# print("Changing Length: ", len(self.bz_line_path))

		if len(self.bz_line_path) > 1:
			pg.draw.lines(self.app.screen, pg.Color("indigo"),
				False, self.bz_line_path, 2)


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

class CubicBezierCurve:
	"""
		Demonstrates generating cubic bezier curves
		*	This demonstration utilizes a cleaner workflow
		within the `update` method.
		*	then the draw method draws the visualization of these. 

		The method used here, which was implicitely used in the
		previous demosntrations, that involves getting the point
		that forms the path of the bezier curve, utlizing
		nested lerps such that the resulting point is a lerp
		along lines formed by outer points which are themselves
		a result of lerps from outermost points that come before it
		is called "De Castelyau's Algorithm"
	"""
	def __init__(self, appRef):
		self.app = appRef
		self.g_rad = 10
		mw, mh = self.app.swidth, self.app.sheight
		yoffu, yoffd = 100, 70
		xoffu, xoffd = 200, 170
		self.points = [
			Point(mw//2 - xoffu, mh//2 + yoffu, self.g_rad),
			Point(mw//2 - xoffd, mh//2 - yoffd, self.g_rad),
			Point(mw//2 + xoffd, mh//2 - yoffd, self.g_rad),
			Point(mw//2 + xoffu, mh//2 + yoffu, self.g_rad)
		]
		self.ln_col1 = pg.Color("white")
		self.ln_col2 = pg.Color("blue")
		self.ln_col3 = pg.Color("red")

		#	contains both lerp points and deep lerp points
		self.lpoints: dict[str, Point] = {}
		self.dlpoints: dict[str, Point] = {}
		self.bz_point = Point(0, 0)

		#	list stores the bezier line's path
		#	it is cleared anytime a point is moved
		self.bz_line_path = []
		self.max_length = 0
		self.hold_flag = False

	def lerp(self, p1: Point, p2: Point, t: float) -> Point:
		return Point(
			p1.x + t * (p2.x - p1.x),
			p1.y + t * (p2.y - p1.y))

	def update(self) -> float:
		t = math.sin(self.app.time) * 0.5 + 0.5
		#	lp - lerp point
		#	the lerping points along the lines defined by each consecutive point
		self.lpoints['lp01'] = self.lerp(self.points[0], self.points[1], t)
		self.lpoints['lp12'] = self.lerp(self.points[1], self.points[2], t)
		self.lpoints['lp23'] = self.lerp(self.points[2], self.points[3], t)

		#	the lerping points along the line from the outer lerping points
		self.dlpoints['lp0112'] = self.lerp(
			self.lpoints['lp01'], self.lpoints['lp12'], t)
		self.dlpoints['lp1223'] = self.lerp(
			self.lpoints['lp12'], self.lpoints['lp23'], t)

		#	the final lerping point that will be used to draw the bezier
		# self.lpoints['lp0112xlp1223'] = lerp(
		self.bz_point = self.lerp(
			self.dlpoints['lp0112'], self.dlpoints['lp1223'], t)

		return t


	def draw(self):
		self.hold_flag = hold_point(self.points, self.g_rad)
		t = self.update()

		if self.hold_flag:
			self.bz_line_path.clear()
			self.max_length = 0

		#	outer most points
		point_coords = []
		for point in self.points:
			point.draw(self.app.screen)
			point_coords.append((point.x, point.y))
		pg.draw.lines(self.app.screen, self.ln_col1,
				False, point_coords, 2)

		#	draw other lines
		lp_coords = []
		for point in list(self.lpoints.values()):
			point.color = self.ln_col2
			point.draw(self.app.screen)
			lp_coords.append((point.x, point.y))
		pg.draw.lines(self.app.screen, self.ln_col2,
				False, lp_coords, 2)

		dlp_coords = []
		for point in list(self.dlpoints.values()):
			point.color = self.ln_col3
			point.draw(self.app.screen)
			dlp_coords.append((point.x, point.y))
		pg.draw.lines(self.app.screen, self.ln_col3,
				False, dlp_coords, 2)

		#	draw path
		if t <= 1e-7:
			if self.max_length == 0:
				self.max_length = len(self.bz_line_path)
		else:
			if self.max_length == 0:
				self.bz_line_path.append((self.bz_point.x, self.bz_point.y))
			# print("BZ Line Path: ", len(self.bz_line_path))


		self.bz_point.colour = pg.Color("white")
		self.bz_point.draw(self.app.screen)
		if len(self.bz_line_path) > 1:
			pg.draw.lines(self.app.screen, pg.Color("white"),
				False, self.bz_line_path, 4)
		

class DynamicBezierCurve:
	"""
		Demonstrates generating bezier curves of
		increasing power of magnitude
	"""
	...

class CubicBezierDynamicGenesis:
	def __init__(self):
		...

	def update(self):
		...

	def draw(self):
		...

class BernsteinPolynomialBezierCurve:
	"""
		Demonstrates drawing a cubic bezier curve
		using Bernstein's Polynomial Method

		Uses a sum of polynomials with time t as the variable.
		It's defined by the formula:
		P(t) = 
			P0 (-t^3 + 3*t^2 - 3*t + 1) +
			P1 (3*t^3  - 6*t^2 + 3 * t) +
			P2 (-3*t^3 + 3*t^2) + 
			P3 (t^3)

		Where P(t) is the point whose varying path traces (draws)
		the bezier curve, and P0 --- P3 are the outermost points that determine
		and affect the path of the bezier curve
	"""
	def __init__(self, appRef):
		self.app = appRef
		self.g_rad = 10
		mw, mh = self.app.swidth, self.app.sheight
		yoffu, yoffd = 100, 70
		xoffu, xoffd = 200, 170
		self.points = [
			Point(mw//2 - xoffu, mh//2 + yoffu, self.g_rad),
			Point(mw//2 - xoffd, mh//2 - yoffd, self.g_rad),
			Point(mw//2 + xoffd, mh//2 - yoffd, self.g_rad),
			Point(mw//2 + xoffu, mh//2 + yoffu, self.g_rad)
		]
		self.ln_col = (255, 255, 255)
		self.bz_col = (255, 255, 0)

		self.bz_point = Point(0, 0)
		self.bz_line_path = []
		self.max_length = 0
		self.hold_flag = False

	# def blend()

	def update(self):
		t = math.sin(self.app.time) * 0.5 + 0.5

		pt = pg.Vector2(0, 0)
		p0 = pg.Vector2(self.points[0].x, self.points[0].y)
		p1 = pg.Vector2(self.points[1].x, self.points[1].y)
		p2 = pg.Vector2(self.points[2].x, self.points[2].y)
		p3 = pg.Vector2(self.points[3].x, self.points[3].y)
		pt = p0 * (-(t ** 3) + 3 * (t ** 2) - 3 * t + 1) +\
			p1 * ( 3 * (t ** 3) - 6 * (t ** 2) + 3 * t) +\
			p2 * (-3 * (t ** 3) + 3 * (t ** 2)) +\
			p3 * t ** 3
		self.bz_point.x = pt.x
		self.bz_point.y = pt.y

		#	color modulation
		# c0 = pg.Vector3(self.ln_col)
		# c1 = pg.Vector3(0, 0, 255)
		# c2 = pg.Vector3(0, 255, 0)
		# c3 = pg.Vector3(255, 255, 0)

		return t

	def draw(self):
		self.hold_flag = hold_point(self.points, self.g_rad)
		t = self.update()

		if self.hold_flag:
			self.bz_line_path.clear()
			self.max_length = 0

		#	outer most points
		point_coords = []
		for idx, point in enumerate(self.points):
			point.draw(self.app.screen)
			point_coords.append((point.x, point.y))
		pg.draw.lines(self.app.screen, self.ln_col,
				False, point_coords, 2)

		#	draw path
		if t <= 1e-7:
			if self.max_length == 0 and len(self.bz_line_path) > 0:
				self.max_length = len(self.bz_line_path)
		else:
			if self.max_length == 0:
				self.bz_line_path.append((self.bz_point.x, self.bz_point.y))
			print("BZ Line Path: ", len(self.bz_line_path))

		self.bz_point.color = self.bz_col
		self.bz_point.draw(self.app.screen)
		if len(self.bz_line_path) > 1:
			pg.draw.lines(self.app.screen, self.bz_point.color,
				False, self.bz_line_path, 4)
		


class App:
	def __init__(self, title:str, width: int, height: int):
		self.swidth, self.sheight = width, height 
		self.screen = pg.display.set_mode((self.swidth, self.sheight))
		self.clock = pg.time.Clock()
		self.title = title
		self.time = 0

		self.demonstrations = [
			Lerp01Animated(self,
				global_rad = 10),
			TwinLerpLinesAnimated(
				self),
			QuadraticBezier(self),
			CubicBezierCurve(self),
			BernsteinPolynomialBezierCurve(self)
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
		# self.demonstrations[0].draw(self.time)
		# self.demonstrations[1].draw()
		# self.demonstrations[2].draw()
		# self.demonstrations[3].draw()
		self.demonstrations[4].draw()


if __name__ == "__main__":
	App("Drawing Bezier Curves", 1200, 675).run()