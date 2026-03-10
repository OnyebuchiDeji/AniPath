"""
	Finding the arc length of a Bezier Curve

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

class BezierArcLength:
	"""
		The hard method: Elliptical Integral Method:
			INT<1,0>[sqrt(f'x(t)^2 + f'y(t)^2)]dt

		Easy Method: Approximation by approximation
		of arc into a number, n, of line segments, and
		finding the sum of the length of these lines. 

		Formula:
			SIGMA<n, i=1>||f(i/n) - f( (i-1) / n )||
	"""
	def __init__(self, appRef, animateId=0):
		self.app = appRef
		self.animate_id = animateId
		self.g_rad = 10
		mw, mh = self.app.swidth, self.app.sheight
		yoffu, yoffd = 100, 70
		xoffu, xoffd = 200, 170
		# self.points = [
		# 	Point(mw//2 - xoffu, mh//2 + yoffu, self.g_rad),
		# 	Point(mw//2 - xoffd, mh//2 - yoffd, self.g_rad),
		# 	Point(mw//2 + xoffd, mh//2 - yoffd, self.g_rad),
		# 	Point(mw//2 + xoffu, mh//2 + yoffu, self.g_rad)
		# ]
		self.points = [
			Point(459, 507, self.g_rad),
			Point(1012, 359, self.g_rad),
			Point(292, 164, self.g_rad),
			Point(705, 213, self.g_rad)
		]
		self.ln_col = (255, 255, 255)
		self.bz_col = (127, 196, 255)
		self.rd_col = (255, 255, 255)	#	road color

		self.bz_point = Point(0, 0)
		self.bz_line_path = []
		self.hold_flag = False
		self.time_step = 0.001
		self.ponce = True
		self.arc_length = 0
		self.line_segment_points = []
		self.anim_points = []
		self.c_dist_lut = {}	#	cumulative distance look up table

	def solve_bezier_point(self, p0: Vector2, p1: Vector2,
		p2: Vector2, p3:Vector2, t:float) -> Vector2:
		return p0 * (-(t ** 3) + 3 * (t ** 2) - 3 * t + 1) +\
					p1 * ( 3 * (t ** 3) - 6 * (t ** 2) + 3 * t) +\
					p2 * (-3 * (t ** 3) + 3 * (t ** 2)) +\
					p3 * t ** 3

	def arc_length_method1(self,
		p0: Vector2, p1: Vector2,
		p2: Vector2, p3:Vector2,
		n=32):
		"""
			*	Subdivide bezier curve into line segments
			and sum the length of each line segment.
			*	The more line segments, n, the more accurate
			the arc measurement will be, though more expensive
			*	However, when the control points are moved,
			and the bezier curve warped, the dots
			that represent the points of the line segments can 
			become unevenly spaced.
			*	Meaning, the line segments
			cease to be the same length due to the warping
			curve.
			*	So the distance values do not correctly translate
			to t values, where t is the parameter that determines
			where on the curve a point could be.
			*	This affects when a point needs to be gotten based
			on its distance traveled on the Bezier curve. It needs
			to be proportional to be accurate.
			*	It makes the dots move at different speeds at different 
			points on the curve.
			*	Equally spaced t values are not equally spaced
			by distance in Bezier curves. They just appear equally spaced in the particular
			starting Sitting Bell Curve
			*	Now, this behaviour can be observed by looking at the graph of the
			first-order derivative of the Bezier Curve.
				-	For the Sitting Bell Curve, the derivative (velocity) magnitude
				results in a curve that almost perfectly sits on a circle, meaning
				the speed is almost constant across the entire curve.
				-	But when any other curve is used, it can be observed that the result
				of the derivative is no longer circular, and the velocity's magnitude (speed)
				is constantly changing

		"""
		sigma = 0
		t = 0
		pt0 = self.solve_bezier_point(p0, p1, p2, p3, 0)
		self.line_segment_points.append(pt0)
		for i in range(1, n):
			t0 = (i - 1) / n  	#	previous t for previous point
			t1 = i / n  		#	current t for current point
			pt0 = self.solve_bezier_point(p0, p1, p2, p3, t0)
			pt1 = self.solve_bezier_point(p0, p1, p2, p3, t1)
			self.line_segment_points.append(pt1)
			sigma += (pt1 - pt0).length()
		return sigma

	def animate_points(self,
		p0: Vector2, p1: Vector2,
		p2: Vector2, p3:Vector2, n=1):
		"""
			*	Utilizes arc length parametrization.
			*	That is, using the max arc length
			it specifies a certain distance
			and uses it and the full arc length 
			to get a t value.

			*	This can be used to draw points on the
			curve at a specified distance.

			*	However, the distance is not uniform
			when the curvature of the curve is warped
			(no longer the Sitting Bell Shape).
			This is characterised by the changing spacing
			between consecutive animated points even though
			the same distance is being used for all the points 
			*	This is also demonstrated for the static points
			on the Bezier Arc
		"""
		if len(self.anim_points) < n:
			self.anim_points = [Vector2()] * n
		# dist = (math.sin(self.app.time) * 0.5 + 0.5) * self.arc_length
		# dist = self.app.time - math.floor(self.app.time)
		for idx in range(0, n):
			#	M1: og
			# dt = math.sin(self.app.time + idx * 0.2) * 0.5 + 0.5 
			#	M2: kind of cool --- faster due to higher frequency
			#	and halves the amplitude and pushes it to positive range 0->1
			# dt = math.pow(math.sin(self.app.time + idx * 0.2), 2)
			#	M3: circular method --- not good at all
			# dt = (math.sin(self.app.time + idx * 0.2) +\
			#  math.cos(self.app.time + idx * 0.2)) * 0.5 + 0.5 
			# fract_t = self.app.time - math.floor(self.app.time)
			# dt = math.pow(math.sin(fract_t + idx * 0.2), 2)

			#	Below is a cool function that was figured out in desmos
			#	at url: https://www.desmos.com/calculator/rsrachwyh4
			# t = math.pi * self.app.time * 0.5 + idx * 0.2
			# kt = (math.atan(-1/(math.tan(t) + 0.1)) / math.pi) + 0.5
			# ft = math.sin(t - math.pi * 0.5) * 0.5 + 0.5
			# # dt = kt * ft
			# #	even better
			# dt = math.pow(kt * ft, 5)
			# dt = (self.app.time - math.floor(self.app.time) + idx * 0.2) * 0.1
			# dist = (dt) * self.arc_length
			# t = (dist) / self.arc_length
			# t = (dist + 0.01 * idx) * self.arc_length / self.arc_length

			dt = (self.app.time + idx * 0.125) * 0.5
			t = (dt - math.floor(dt)) * self.arc_length
			t = t / self.arc_length
			self.anim_points[idx] = self.solve_bezier_point(p0, p1, p2, p3, t)


	def cumulative_distance_lut(self,
		p0: Vector2, p1: Vector2,
		p2: Vector2, p3:Vector2,
		n=32):
		"""
			Generates a look up table
			that stores every t value
			for every distance sum
		"""
		sigma = 0
		t0 = 0
		pt0 = self.solve_bezier_point(p0, p1, p2, p3, 0)
		self.c_dist_lut[t0] = 0
		for i in range(1, n):
			t0 = (i - 1) / n  	#	previous t for previous point
			t1 = i / n  		#	current t for current point
			pt0 = self.solve_bezier_point(p0, p1, p2, p3, t0)
			pt1 = self.solve_bezier_point(p0, p1, p2, p3, t1)
			sigma += (pt1 - pt0).length()
			self.c_dist_lut[t1] = sigma
		print("Cumulative Distance LUT: ", self.c_dist_lut)
		return sigma

	def get_t_by_distance_from_lut(self, s:float):
		"""
			s: distance input to find t value for

			*	The old way meant using equally spaced t values
			to get points on the curve, which resulted in those
			points being unequally spaced.
			*	This new way uses a chosen distance value and
			the distance cumulative look-up-table to get the 
			proportional t values that result in equally spaced
			distances, according to the distance value
			specified by s.

			*	How?
				-	Find fixed distance values
				in the Cumulative Look-up Table (cLUT)
				that the disance falls within. That is,
				find the upper-bound and lower-bound distance
				values that `s` falls within.
				-	Then lerp between the lower and upper
				t values of those fixed distance values
				-	Return that t  
		"""
		a = 0 #	lower distance limit
		b = 0 #	upper distance limit
		ds = 0 #	distance difference

		c_dist_lut_ls = list(self.c_dist_lut.values())
		c_t_keys_lut_ls = list(self.c_dist_lut.keys())

		dv = c_dist_lut_ls[0] 	#	distance value
		ds = abs(s - dv)		#	distance from s
		#	Find the index of the closest distance
		for idx in range(1, len(c_dist_lut_ls)):
			cdv = c_dist_lut_ls[idx]	#	current distance value
			cds = abs(s - cdv)			#	current distance from s
			if cds < ds:
				ds = cds
				dv = cdv

		#	target index --- index of the closest
		print("Closest Value: ", dv)
		t_idx = c_dist_lut_ls.index(dv)
		print("Closest Value Idx: ", t_idx)
		#	if the input distance is equal to
		#	the cumulative distance value that
		# 	had the closest distance
		#	to s, then return the t value of that
		#	cumulative distance value
		if s == c_dist_lut_ls[t_idx]:
			return c_t_keys_lut_ls[t_idx]
		elif s < c_dist_lut_ls[t_idx]:
			a = c_dist_lut_ls[t_idx - 1]
			b = c_dist_lut_ls[t_idx]
		elif s > c_dist_lut_ls[t_idx]:
			a = c_dist_lut_ls[t_idx]
			b = c_dist_lut_ls[t_idx + 1]

		#	when limits are gotten:
		t0 = c_t_keys_lut_ls[c_dist_lut_ls.index(a)]
		t1 = c_t_keys_lut_ls[c_dist_lut_ls.index(b)]

		# lerp between t0 and t1 by weight of s
		wts = (s - a) / (b - a)

		return t0 + wts * (t1 - t0)

	def animate_points_v2(self,
		p0: Vector2, p1: Vector2,
		p2: Vector2, p3:Vector2, n=1):
		"""
			This version of the animated points utilizes
			the cumu
		"""
		if len(self.anim_points) < n:
			self.anim_points = [Vector2()] * n
		# dist = self.app.time - math.floor(self.app.time)
		for idx in range(0, n):
			# dist = (math.sin(self.app.time + idx * 0.2) * 0.5 + 0.5) * self.arc_length
			t = (self.app.time + idx * 0.125) * 0.5
			dist = (t - math.floor(t)) * self.arc_length
			t = self.get_t_by_distance_from_lut(dist)
			self.anim_points[idx] = self.solve_bezier_point(p0, p1, p2, p3, t)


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
		
		if self.ponce:
			self.arc_length = self.arc_length_method1(p0, p1, p2, p3)
			# print("Arc Length: {:.2f} units".format(self.arc_length))
			self.cumulative_distance_lut(p0, p1, p2, p3)
			self.ponce = False

		if self.animate_id == 0:
			self.animate_points(p0, p1, p2, p3, n=7)
		elif self.animate_id == 1:
			self.animate_points_v2(p0, p1, p2, p3, n=7)

	def draw(self):
		self.hold_flag = hold_point(self.points, self.g_rad)
		self.update()
		if self.hold_flag:
			# print(self.points)
			self.line_segment_points.clear()
			self.anim_points.clear()
			self.ponce = True

		#	outer most points
		point_coords = []
		for idx, point in enumerate(self.points):
			point.draw(self.app.screen)
			point_coords.append((point.x, point.y))
		pg.draw.lines(self.app.screen, self.ln_col,
				False, point_coords, 1)

		#	draw bezier curve
		if len(self.bz_line_path) > 1:
			pg.draw.lines(self.app.screen, self.bz_col,
				False, self.bz_line_path, 2)

		# #	draw the points representing the line segments
		# for p in self.line_segment_points:
		# 	pg.draw.circle(self.app.screen,
		# 	self.bz_col, p, 5, width=2)

		#	draw the animated points as arrows
		for p in self.anim_points:
			pg.draw.circle(self.app.screen,
				(255, 0, 0), p, 10, width=2)

class App:
	def __init__(self, title:str, width: int, height: int):
		self.swidth, self.sheight = width, height 
		self.screen = pg.display.set_mode((self.swidth, self.sheight))
		self.clock = pg.time.Clock()
		self.title = title
		self.time = 0

		#	animate id of 0 shows the disuniform arclength
		#	parameterization
		#	nimate id of 1 shows the uniform arc-length parameterization
		self.demonstrations = [
			BezierArcLength(self, animateId=1)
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