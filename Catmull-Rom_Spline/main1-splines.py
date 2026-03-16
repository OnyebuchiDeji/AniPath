"""
	Drawing Spline using the Catmull-ROM method

	Simplest form, a Catmull-ROM spline (CRS) contains
	four points.
	p0, p1, p2, p3
	The CR spline only generates a curve between p1 and p2
	and uses p0 and p3 as a guide to what angle the curve should be
	as it goes through the points p1 and p2 for every time step t.

	time step, t, begins at 0 for p1 and ends at 1 at p2.

	The curves can also be 3-dimensional.

	How do they work?

	Consider that as the point tracing the path of the spline moves away from
	p1 to p2, it is as though it is becoming more influenced by p2 and less
	by p1 (since it goes further).
	So if the pointlies driectly midpoint of p1 and p2, it is equally influenced
	by both.

	But if it lies directly on either p1 or p2, it is not influenced by the other at
	all.
	
	What do P0 and P3 do?
	Without them, the line between p1 and p2 will be a straight line.
	Hence, p0 and p3 influence the line by repelling the target point (the
	point that traces the spline).

	Consider their influence formulas (you can view them on Desmos Graphing Caluclator)
	and consider that only values between x-axis values 0->1 are considered.

	Below is the cubic spline formula

	P0 -> y1 = -x^3 + 2x^2 - x
	P1 -> y2 = 3x^3 - 5x^2 + 2
	P2 -> y3 = -3x^3 + 4x^2 + x
	P3 -> y4 = x^3 - x^2

	#	But note that the formulas above cause an influence between 0 and 2.
	So the values need to be halved when applying them to the control points
	p0, p1, p2, p3, to calculate the spline point that traces the spline curve

	P1 mirrors P2 and P0 mirrors P3

	These are formulas for each component of the point vector (the vector to be gotten
	that traces the path of the cubic spline).


	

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
		if closestdp < g_rad + 5:
			closest.x = m_pos.x
			closest.y = m_pos.y
			closest.color = purple
			return True
	for point in points:
		if point == closest:
			continue
		point.color = white
	return False


class CatmullRom1():
	"""
		Demonstrates the spline with just 2 control points
	"""
	def __init__(self, appRef):
		self.app = appRef
		self.g_rad = 10
		# self.points = [Point(10, 41, self.g_rad),
		# 		Point(40, 41, self.g_rad),
		# 		Point(70, 41, self.g_rad),
		# 		Point(100, 41, self.g_rad)]

		mw, mh = self.app.swidth // 2, self.app.sheight // 2
		yoffu, yoffd = 100, 70
		xoffu, xoffd = 200, 150
		self.points = [Point(mw - xoffu, mh + yoffd, self.g_rad),
						Point(mw - xoffd, mh - yoffd, self.g_rad),
						Point(mw + xoffd, mh - yoffd, self.g_rad),
						Point(mw + xoffu, mh + yoffd, self.g_rad)]

		self.spline_path = []

	def init_point(self) -> Point:
		return Point(
			rnd.randint(0, self.app.swidth),
			rnd.randint(0, self.app.sheight),
			self.global_rad, self.cols[0]
			)

	def get_spline_point(self, t):

		tt: float = t ** 2
		ttt: float = t ** 3

		q1: float = -ttt + 2.0 * tt - t
		q2: float = 3.0 * ttt - 5.0 * tt + 2.0
		q3: float = -3.0 * ttt + 4.0 * tt + t
		q4: float = ttt - tt

		p0 = Vector2(self.points[0].x, self.points[0].y)
		p1 = Vector2(self.points[1].x, self.points[1].y)
		p2 = Vector2(self.points[2].x, self.points[2].y)
		p3 = Vector2(self.points[3].x, self.points[3].y)

		pt: Vector2 = 0.5 * (p0 * q1 + p1 * q2 + p2 * q3 + p3 * q4)

		return Point(pt.x, pt.y) 


	def update(self):
		self.spline_path.clear()
		t = 0
		while t < 1:
			pt = self.get_spline_point(t)
			self.spline_path.append(
				Vector2(pt.x, pt.y)
				)
			t += 0.001


	def draw(self):
		self.update()

		hold_point(self.points, self.g_rad)


		for point in self.points:
			point.draw(self.app.screen)

		if len(self.spline_path) > 0:
			pg.draw.lines(self.app.screen, (255,)*3,
				False, self.spline_path, 4)


class CatmullRom2():
	"""
		Demonstrates the spline with more control points
	"""
	def __init__(self, appRef):
		self.app = appRef
		self.g_rad = 10
		mw, mh = self.app.swidth // 2, self.app.sheight // 2
		yoffu, yoffd = 100, 70
		xoffu, xoffd = 200, 150
		#	 the first and last points are the only control points
		self.points = [
						Point(10 + 20, mh + yoffd, self.g_rad),
						Point(120 + 20, mh + yoffd, self.g_rad),
						Point(240 + 20, mh + yoffd, self.g_rad),
						Point(360 + 20, mh + yoffd, self.g_rad),
						Point(480 + 20, mh + yoffd, self.g_rad),
						Point(600 + 20, mh + yoffd, self.g_rad),
						Point(720 + 20, mh + yoffd, self.g_rad),
						Point(940 + 20, mh + yoffd, self.g_rad),
						Point(1060 + 20, mh + yoffd, self.g_rad),
						Point(1180, mh + yoffd, self.g_rad),
						]

		self.spline_path = []

	def init_point(self) -> Point:
		return Point(
			rnd.randint(0, self.app.swidth),
			rnd.randint(0, self.app.sheight),
			self.global_rad, self.cols[0]
			)

	def get_spline_point(self, t):

		"""
		 	this is a way of selecting the points
			based on the value of t
			using floor is a way of getting the index
			done by Javidx9

			In the first part, where t < 1,
		 	index = 0.
		 	So p1's index = 0, p2's = 2, p3's = 3, and p0's = 0

		 	But when t > 1 and < 2
		 	index = 1...

		 	And so on...	

		 	This way, a spline is drawn between each consecutive line,
		 	save the first and last.

		 	And the points representing the controls p0 and p3 for each
		 	consecutive point set moves.
		"""
		p1idx = math.floor(t) + 1
		p2idx = p1idx + 1
		p3idx = p2idx + 1
		p0idx = p1idx - 1

		#	doing the below now gets the floating
		#	point values of t, so that the formula
		#	below that requires t to move between 0 and 1
		#	can work
		t = t - math.floor(t)

		tt: float = t ** 2
		ttt: float = t ** 3

		q1: float = -ttt + 2.0 * tt - t
		q2: float = 3.0 * ttt - 5.0 * tt + 2.0
		q3: float = -3.0 * ttt + 4.0 * tt + t
		q4: float = ttt - tt


		p0 = Vector2(self.points[p0idx].x, self.points[p0idx].y)
		p1 = Vector2(self.points[p1idx].x, self.points[p1idx].y)
		p2 = Vector2(self.points[p2idx].x, self.points[p2idx].y)
		p3 = Vector2(self.points[p3idx].x, self.points[p3idx].y)

		pt: Vector2 = 0.5 * (p0 * q1 + p1 * q2 + p2 * q3 + p3 * q4)

		return Point(pt.x, pt.y) 


	def update(self):
		self.spline_path.clear()
		t = 0
		#	modified the limit of t
		#	when there were 4 points, with 2 controls (p0 and p3)...
		#	so, 4 - 2 = 2,  2 / 2 =? t <= 1, since the curve (spline)
		#	is only drawn between 2 middle points (p1 and p2)
		#	now, there are 10 points (with 2 controls)
		#	so 10 - 2 = 8, 8 / 2 => t < = 4 
		#	At least, this (the above) was what I thought was correct
		# while t <= (len(self.points) - 2) / 2:
		#	Turns out Javid's is the best way
		#	since you want all the point connections
		#	to have their splines drawn individually,
		#	needing a different time line, that is, t > 1

		#	For 4 points, with 2 control points,
		#	only one spline line was drawn (since control points
		#	don't touch the spline)
		#	
		#	But for 10 points, with the two end-to-end control points,
		#	each consecutive point from the second to first control point
		#	must act like a control point to the next 4 sets (something like that)

		#	To figure it out, draw out the 10 points, and excluding the
		#	end-to-end control points, draw lines connecting each point in-between
		#	there are 7 (seven) lines in number
		#	Hence, why below, 3 (three) is subtracted from
		#	the length of `self.points` (which is 10)


		#	The - 3.0 is to prevent drawing the two control points
		#	at either ends of the spline
		while t < (float(len(self.points)) - 3.0):
			pt = self.get_spline_point(t)
			self.spline_path.append(
				Vector2(pt.x, pt.y)
				)
			t += 0.001


	def draw(self):
		self.update()

		hold_point(self.points, self.g_rad)


		for point in self.points:
			point.draw(self.app.screen)

		if len(self.spline_path) > 0:
			pg.draw.lines(self.app.screen, (255,)*3,
				False, self.spline_path, 4)


class CatmullRom2B():
	"""
		Demonstrates the spline with more control points
		but done my way
	"""
	def __init__(self, appRef):
		self.app = appRef
		self.g_rad = 10
		mw, mh = self.app.swidth // 2, self.app.sheight // 2
		yoffu, yoffd = 100, 70
		xoffu, xoffd = 200, 150
		#	 the first and last points are the only control points
		self.points = [
						Point(10 + 20, mh + yoffd, self.g_rad),
						Point(120 + 20, mh + yoffd, self.g_rad),
						Point(240 + 20, mh + yoffd, self.g_rad),
						Point(360 + 20, mh + yoffd, self.g_rad),
						Point(480 + 20, mh + yoffd, self.g_rad),
						Point(600 + 20, mh + yoffd, self.g_rad),
						Point(720 + 20, mh + yoffd, self.g_rad),
						Point(940 + 20, mh + yoffd, self.g_rad),
						Point(1060 + 20, mh + yoffd, self.g_rad),
						Point(1180, mh + yoffd, self.g_rad),
						]

		self.spline_path = []

	def init_point(self) -> Point:
		return Point(
			rnd.randint(0, self.app.swidth),
			rnd.randint(0, self.app.sheight),
			self.global_rad, self.cols[0]
			)

	def get_spline_point(self, t):
		"""
			There must be 2 control points
			and 2 other points between which 
			the path is drawn.


			This is almost like Javid's way.
		"""
		#	since t goes past 1,
		#	use the fractional part
		#	that groes from between 0->1
		tidx = math.floor(t)
		t = t - tidx
		tt: float = t ** 2
		ttt: float = t ** 3

		q: list[float] = [
			-ttt + 2.0 * tt - t,
			3.0 * ttt - 5.0 * tt + 2.0,
			-3.0 * ttt + 4.0 * tt + t,
			ttt - tt
		]

		"""
			There must be 2 control points
			and 2 other points between which 
			the path is drawn.
			
			When self.points was length 4,
			p0 = idx 0
			p1 = idx 1
			p2 = idx 2
			p3 = idx 3

			Since self.points is now length 10
			the index moves one step forward

			and must get the next 3 points
			hence why the index ends before
			len(self.point) - 3 = 10 - 3 = 7
			So range goes from idx 0->6 
			at idx 6:
				p0 = 6
				p1 = 7
				p2 = 8
				p3 = 9

			This way, all the points are properly gotten
			and assigned to p0, p1, p2, p3

			giving the same effect as Javid's method
		"""
		p = []
		#	so when t > 0 and t < 1, pidx = 0 and goes up to 3
		#	t > 1 and t < 2, pidx = 1
		#	...
		#	t > 6 and t < 7, pidx = 6 (max since it's while t < 7)
		#	where 7 is gotten from len(self.point) - 3
		qidx = 0
		for pidx in range(tidx, tidx + 4):
			p.append(0.5 * q[qidx] * Vector2(self.points[pidx].x, self.points[pidx].y))
			qidx += 1

		pt: Vector2 = Vector2()
		for v in p:
			pt += v

		return Point(pt.x, pt.y) 


	def update(self):
		self.spline_path.clear()
		t = 0
		#	Above is my method
		while t < float(len(self.points)) - 3.0:
			pt = self.get_spline_point(t)
			self.spline_path.append(
				Vector2(pt.x, pt.y)
				)
			t += 0.001


	def draw(self):
		self.update()

		hold_point(self.points, self.g_rad)


		for point in self.points:
			point.draw(self.app.screen)

		if len(self.spline_path) > 0:
			pg.draw.lines(self.app.screen, (255,)*3,
				False, self.spline_path, 4)


class CatmullRom3():
	"""
		Demonstrates the spline but looped
	"""
	def __init__(self, appRef):
		self.app = appRef
		self.g_rad = 10
		mw, mh = self.app.swidth // 2, self.app.sheight // 2
		yoffu, yoffd = 100, 70
		xoffu, xoffd = 200, 150
		#	 the first and last points are the only control points
		self.points = [
						Point(5 + 10, mh + yoffd, self.g_rad),
						Point(120 + 10, mh + yoffd, self.g_rad),
						Point(240 + 10, mh + yoffd, self.g_rad),
						Point(360 + 10, mh + yoffd, self.g_rad),
						Point(480 + 10, mh + yoffd, self.g_rad),
						Point(600 + 10, mh + yoffd, self.g_rad),
						Point(720 + 10, mh + yoffd, self.g_rad),
						Point(940 + 10, mh + yoffd, self.g_rad),
						Point(1060 + 10, mh + yoffd, self.g_rad),
						Point(1180, mh + yoffd, self.g_rad),
						]

		self.spline_path = []

	def init_point(self) -> Point:
		return Point(
			rnd.randint(0, self.app.swidth),
			rnd.randint(0, self.app.sheight),
			self.global_rad, self.cols[0]
			)

	def get_spline_point(self, t):
		"""
			Joining the ends to form a loop
			Includes wrapping the indices around by the number
			of `self.points` that exist.
	
			The looping below is quite intuitive.

			There are no end-to-end control points.
			A spline is drawn between every point
			and every 4 consecutive points act
			like the first spline example showed/

			The below is unique since p0, the first point
			wraps around 
		"""
		p1idx = math.floor(t)	#	now p1
		p2idx = (p1idx + 1) % len(self.points) 
		p3idx = (p2idx + 1) % len(self.points)
		p0idx = p1idx - 1 if p1idx > 1 else len(self.points) - 1 

		#	doing the below now gets the floating
		#	point values of t, so that the formula
		#	below that requires t to move between 0 and 1
		#	can work
		t = t - math.floor(t)

		tt: float = t ** 2
		ttt: float = t ** 3

		q1: float = -ttt + 2.0 * tt - t
		q2: float = 3.0 * ttt - 5.0 * tt + 2.0
		q3: float = -3.0 * ttt + 4.0 * tt + t
		q4: float = ttt - tt


		p0 = Vector2(self.points[p0idx].x, self.points[p0idx].y)
		p1 = Vector2(self.points[p1idx].x, self.points[p1idx].y)
		p2 = Vector2(self.points[p2idx].x, self.points[p2idx].y)
		p3 = Vector2(self.points[p3idx].x, self.points[p3idx].y)

		pt: Vector2 = 0.5 * (p0 * q1 + p1 * q2 + p2 * q3 + p3 * q4)

		return Point(pt.x, pt.y) 


	def update(self):
		self.spline_path.clear()
		t = 0
		#	For being looped, the drawing function must
		#	go through all points
		while t < float(len(self.points)):
			pt = self.get_spline_point(t)
			self.spline_path.append(
				Vector2(pt.x, pt.y)
				)
			t += 0.001


	def draw(self):
		self.update()

		hold_point(self.points, self.g_rad)


		for point in self.points:
			point.draw(self.app.screen)

		if len(self.spline_path) > 0:
			pg.draw.lines(self.app.screen, (255,)*3,
				False, self.spline_path, 4)



class CatmullRom4():
	"""
		Demonstrates moving along the looped Spline's Path
	"""
	def __init__(self, appRef):
		self.app = appRef
		self.g_rad = 10
		mw, mh = self.app.swidth // 2, self.app.sheight // 2
		yoffu, yoffd = 100, 70
		xoffu, xoffd = 200, 150
		#	 the first and last points are the only control points
		# self.points = [
		# 				Point(5 + 10, mh + yoffd, self.g_rad),
		# 				Point(120 + 10, mh + yoffd, self.g_rad),
		# 				Point(240 + 10, mh + yoffd, self.g_rad),
		# 				Point(360 + 10, mh + yoffd, self.g_rad),
		# 				Point(480 + 10, mh + yoffd, self.g_rad),
		# 				Point(600 + 10, mh + yoffd, self.g_rad),
		# 				Point(720 + 10, mh + yoffd, self.g_rad),
		# 				Point(940 + 10, mh + yoffd, self.g_rad),
		# 				Point(1060 + 10, mh + yoffd, self.g_rad),
		# 				Point(1180, mh + yoffd, self.g_rad),
		# 				]
		self.points = [
				Point(160, 467, self.g_rad),
				Point(115, 277, self.g_rad),
				Point(376, 258, self.g_rad),
				Point(515, 225, self.g_rad),
				Point(671, 254, self.g_rad),
				Point(751, 308, self.g_rad),
				Point(866, 398, self.g_rad),
				Point(859, 538, self.g_rad),
				Point(531, 552, self.g_rad),
				Point(315, 519, self.g_rad),
				]

		self.spline_path = []
		self.arrow_t = 0.0
		self.arrow_grad = Vector2(0,0)
		self.arrow = Point(0, 0, self.g_rad, col=(255, 0, 0))
		self.now = 0

	def init_point(self) -> Point:
		return Point(
			rnd.randint(0, self.app.swidth),
			rnd.randint(0, self.app.sheight),
			self.global_rad, self.cols[0]
			)

	def get_spline_point(self, t)->Vector2:
		"""
			Joining the ends to form a loop
			Includes wrapping the indices around by the number
			of `self.points` that exist.

		"""
		p1idx = math.floor(t)	#	now p1
		p2idx = (p1idx + 1) % len(self.points) 
		p3idx = (p2idx + 1) % len(self.points)
		p0idx = p1idx - 1 if p1idx > 1 else len(self.points) - 1 

		#	doing the below now gets the floating
		#	point values of t, so that the formula
		#	below that requires t to move between 0 and 1
		#	can work
		t = t - math.floor(t)

		tt: float = t ** 2
		ttt: float = t ** 3

		q1: float = -ttt + 2.0 * tt - t
		q2: float = 3.0 * ttt - 5.0 * tt + 2.0
		q3: float = -3.0 * ttt + 4.0 * tt + t
		q4: float = ttt - tt


		p0 = Vector2(self.points[p0idx].x, self.points[p0idx].y)
		p1 = Vector2(self.points[p1idx].x, self.points[p1idx].y)
		p2 = Vector2(self.points[p2idx].x, self.points[p2idx].y)
		p3 = Vector2(self.points[p3idx].x, self.points[p3idx].y)

		pt: Vector2 = 0.5 * (p0 * q1 + p1 * q2 + p2 * q3 + p3 * q4)

		return pt


	def get_elapsed_time(self) -> float:
		elapsed = self.app.time - self.now
		self.now = self.app.time
		return elapsed

	def controls(self):
		elapsed = self.get_elapsed_time()
		keys = pg.key.get_pressed()

		if keys[pg.K_a]:
			self.arrow_t -= 5.0 * elapsed

		if keys[pg.K_d]:
			self.arrow_t += 5.0 * elapsed

		if self.arrow_t >= float(len(self.points)):
			self.arrow_t -= float(len(self.points))
		if self.arrow_t < 0.0:
			self.arrow_t += float(len(self.points))

	def get_spline_gradient(self, t)->Vector2:
		"""
			Using the derivative of the spline
			formula to get the tangent
			at point t
		"""
		p1idx = math.floor(t)	#	now p1
		p2idx = (p1idx + 1) % len(self.points) 
		p3idx = (p2idx + 1) % len(self.points)
		p0idx = p1idx - 1 if p1idx > 1 else len(self.points) - 1 

		#	doing the below now gets the floating
		#	point values of t, so that the formula
		#	below that requires t to move between 0 and 1
		#	can work
		t = t - math.floor(t)

		tt: float = t * t

		q1: float = -3.0 * tt + 4.0 * t - 1 
		q2: float = 9.0 * tt - 10.0 * t
		q3: float = -9.0 * tt + 8.0 * t + 1.0
		q4: float = 3.0 * tt - 2.0 * t


		p0 = Vector2(self.points[p0idx].x, self.points[p0idx].y)
		p1 = Vector2(self.points[p1idx].x, self.points[p1idx].y)
		p2 = Vector2(self.points[p2idx].x, self.points[p2idx].y)
		p3 = Vector2(self.points[p3idx].x, self.points[p3idx].y)

		pt: Vector2 = 0.5 * (p0 * q1 + p1 * q2 + p2 * q3 + p3 * q4)

		return pt


	def draw_arrow(self, tipPos: Vector2, orientation: Vector2, col=(255, 0, 255)):

		tt: Vector2 = tipPos #	triangle tip
		th = 15.0 	#	triangle height
		thw = 10.0#	triangle half-width

		#	draw the rest of the triangle from the tip
		#	using the orientation
		tb: Vector2 = tt - orientation * th #	triangle bottom
		# rotate tangent/orientation by 90 to get normal
		normal = orientation.rotate_rad(math.pi / 2.0).normalize()
		tbl: Vector2 = tb + normal * thw
		tbr: Vector2 = tb - normal * thw

		# print("TT, TBL, TBR:", tt, tbl, tbr)

		pg.draw.polygon(self.app.screen, col, [
			(tt.x, tt.y), (tbl.x, tbl.y), (tbr.x, tbr.y)
			], width=4)
		

	def update(self):
		self.controls()
		self.spline_path.clear()
		t = 0
		#	For being looped, the drawing function must
		#	go through all points
		while t < float(len(self.points)):
			self.spline_path.append(
				self.get_spline_point(t)
				)
			t += 0.001

		at: Vector2 = self.get_spline_point(self.arrow_t)
		self.arrow.x = at.x
		self.arrow.y = at.y
		self.arrow_grad = self.get_spline_gradient(self.arrow_t).normalize()


	def draw(self):
		self.update()

		hold_point(self.points, self.g_rad)
			# print(self.points)


		for point in self.points:
			point.draw(self.app.screen)

		if len(self.spline_path) > 0:
			pg.draw.lines(self.app.screen, (255,)*3,
				False, self.spline_path, 2)

		#	draw arrow
		self.draw_arrow(
			Vector2(self.arrow.x, self.arrow.y),
			self.arrow_grad, col=(255, 255, 0)
			)
		self.arrow.draw(self.app.screen)


class App:
	def __init__(self, title:str, width: int, height: int):
		self.swidth, self.sheight = width, height 
		self.screen = pg.display.set_mode((self.swidth, self.sheight))
		self.clock = pg.time.Clock()
		self.title = title
		self.time = 0

		self.demonstrations = [
			CatmullRom1(self),
			CatmullRom2(self),
			CatmullRom2B(self),
			CatmullRom3(self),
			CatmullRom4(self)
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
		# self.demonstrations[0].draw()
		# self.demonstrations[1].draw()
		self.demonstrations[2].draw()
		# self.demonstrations[3].draw()
		# self.demonstrations[4].draw()


if __name__ == "__main__":
	App("Drawing Catmull-ROM Splines - 1", 1200, 675).run()