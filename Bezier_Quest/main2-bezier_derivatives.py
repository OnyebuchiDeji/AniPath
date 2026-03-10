"""
	Demonstrates derivatives from the Bezier formula
	---	specifically on Bernstein Polynomial formula
	for the Bezier Curve.

	The derivative of a Cubic Polynomial Bezier curve
	is a Quadratic Bezier curve.

	Hence, the derivative of a Bezier curve is always
	a Bezier curve of one degree lower.

	By finding the derivative of the bezier at a particular time
	offset, one can obtain the direction vector of the curve at that time stamp.

	This vector is tangent to the curve, meaning it denotes the slope/gradient/orientation
	of the curve at that point/timestamp.

	Hence, by rotating that vector by 90 degrees, one can find the normal vector to the
	curve at that point.

	The normal vector can be used to obtain local coordinates that are offset to the curve.
	That is, points that are adjacent to the curve and parallel to each point on the curve
	at the same time --- like the width of a winding road.

	Hence, objects like roads in both 2D and 3D can be created.

	The derivative of the Bernstein Polynomial:
	P'(t) = 
		P0 * (-3*t^2 + 6*t -3) +
		P1 * (9*t^2 - 12*t + 3) +
		P2 * (-9*t^2 + 6*t) + 
		P3 * 3*t^2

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

class BezierRoad:
	"""
		By finding the derivative of the Bernstein Polynomial formula
		the tangent vector to the curve at each timestamp can be obtained.

		THe normal vector can be gotten from this tangent vector
		and used to define points offset from the curve's path
		but with the same orientation as those on the curve, hence
		formung roads.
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
		self.rd_col = (255, 255, 255)	#	road color

		# self.bz_point = Point(0, 0)
		self.bz_line_path = []
		self.hold_flag = False

		self.rd_width = 20 		#	road width
		self.rd_path_1 = [] 	#	the path for one side of the road
		self.rd_path_2 = []		#	the path for the other side of the road

		self.time_step = 0.001

	def update(self):
		# t = math.sin(self.app.time) * 0.5 + 0.5
		t = 0.0
		self.bz_line_path.clear()
		self.rd_path_1.clear()
		self.rd_path_2.clear()
		while t < 1:
			t += self.time_step
			pt = pg.Vector2(0, 0)
			p0 = pg.Vector2(self.points[0].x, self.points[0].y)
			p1 = pg.Vector2(self.points[1].x, self.points[1].y)
			p2 = pg.Vector2(self.points[2].x, self.points[2].y)
			p3 = pg.Vector2(self.points[3].x, self.points[3].y)
			pt = p0 * (-(t ** 3) + 3 * (t ** 2) - 3 * t + 1) +\
				p1 * ( 3 * (t ** 3) - 6 * (t ** 2) + 3 * t) +\
				p2 * (-3 * (t ** 3) + 3 * (t ** 2)) +\
				p3 * t ** 3
			self.bz_line_path.append((pt.x, pt.y))
			#	solve for tangent vector using derivative
			#	tangent vector
			tv = pg.Vector2(0, 0)
			tv = p0 * (-3 * (t ** 2) + 6 * t - 3) +\
				p1 * (9 * (t ** 2) - 12 * t + 3) +\
				p2 * (-9 * (t ** 2) + 6 * t) +\
				p3 * 3 * (t ** 2)

			#	normal vector
			c = math.cos
			s = math.sin
			a = math.pi / 2.0
			nv = Vector2(0, 0)
			nv.x = tv.x * c(a) - tv.y * s(a)
			nv.y = tv.x * s(a) + tv.y * c(a)
			nv = nv.normalize()

			nv_p1 = pt + self.rd_width * nv
			nv_p2 = pt - self.rd_width * nv
			self.rd_path_1.append((nv_p1.x, nv_p1.y))
			self.rd_path_2.append((nv_p2.x, nv_p2.y))


	def draw(self):
		self.hold_flag = hold_point(self.points, self.g_rad)
		t = self.update()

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

		#	draw bezier road other paths
		if len(self.rd_path_1) > 1:
			pg.draw.lines(self.app.screen, self.rd_col,
					False, self.rd_path_1, 2)
		if len(self.rd_path_1) > 1:
			pg.draw.lines(self.app.screen, self.rd_col,
					False, self.rd_path_2, 2)

		#	draw lines connecting two road ends across path's width
		for idx in range(0, len(self.rd_path_1), 50):
			pg.draw.line(self.app.screen, (120, 120, 120),
				(self.rd_path_1[idx][0], self.rd_path_1[idx][1]),
				(self.rd_path_2[idx][0], self.rd_path_2[idx][1]))  

class BezierDerivatives:
	"""
		*	Visualizes the results of the derivatives of the Bernstein Polynomial
		formula for the Bezier curve, to the first, second and third order for 
		velocity, acceleration, and Jerk.
		*	Velocity is represented as a length-varying 2D vector
		*	Acceleration is also visualized as a length-varying 2D vector
		*	Jerk is a constant 2D value reprsented as a vector from the current
			point on the Bezier path.
			-	The Jerk Vector is pretty useless for a cubic bezier curve, but may be useful
			for higher orders of beziers
	"""
	def __init__(self, appRef):
		self.app = appRef
		self.g_rad = 10
		mw, mh = self.app.swidth, self.app.sheight
		yoffu, yoffd = 100, 70
		xoffu, xoffd = 200, 170
		self.points = [
			Point(mw//2 - xoffu, mh//2 + yoffu, self.g_rad),
			Point(mw//2 + xoffu, mh//2 + yoffu + 50, self.g_rad),
			Point(mw//2 + xoffu, mh//2 - yoffu - 50, self.g_rad),
			Point(mw//2 - xoffd, mh//2 - yoffd, self.g_rad)
		]
		self.ln_col = (255,) * 3
		self.bz_col = (255,) * 3 

		self.bz_point = Point(0, 0)
		self.bz_line_path = []
		self.hold_flag = False
		self.max_length = 0
		self.vel_vector = pg.Vector2(0,0)
		self.acc_vector = pg.Vector2(0,0)
		self.jerk_vector = pg.Vector2(0,0)

	def update(self):
		t = math.sin(self.app.time) * 0.5 + 0.5
		pt = pg.Vector2(0, 0)
		p0 = pg.Vector2(self.points[0].x, self.points[0].y)
		p1 = pg.Vector2(self.points[1].x, self.points[1].y)
		p2 = pg.Vector2(self.points[2].x, self.points[2].y)
		p3 = pg.Vector2(self.points[3].x, self.points[3].y)
		#	the cubic bezier point
		pt = p0 * (-(t ** 3) + 3 * (t ** 2) - 3 * t + 1) +\
			p1 * ( 3 * (t ** 3) - 6 * (t ** 2) + 3 * t) +\
			p2 * (-3 * (t ** 3) + 3 * (t ** 2)) +\
			p3 * t ** 3
		self.bz_line_path.append((pt.x, pt.y))
		self.bz_point.x = pt.x
		self.bz_point.y = pt.y

		#	solve for velocity vector -- first order derivative
		self.vel_vector = p0 * (-3 * (t ** 2) + 6 * t - 3) +\
			p1 * (9 * (t ** 2) - 12 * t + 3) +\
			p2 * (-9 * (t ** 2) + 6 * t) +\
			p3 * 3 * (t ** 2)
		# self.vel_vector = self.vel_vector.normalize()

		#	solve for acceleration vector -- second order derivative
		self.acc_vector = p0 * (-6 * t + 6) +\
			p1 * (18 * t - 12) +\
			p2 * (-18 * t + 6) +\
			p3 * 6 * t

		#	solve for jerk vector -- third order derivative
		self.jerk_vector = p0 * -6 +\
			p1 * 18 + p2 * -18 + p3 * 6

		return t


	def draw_arrow(self, p0: tuple[float, float], p1: tuple[float, float], col: tuple[int, int, int]):
		pg.draw.line(self.app.screen, col, p0, p1, width=5)

		#	draw triangle as arrow head
		th = 10 	#	triangle height
		tw = 10
		# -----------------------
		# rotate triangle's bottom left and right points
		# to fit orientation of vector p1 - po, facing p1
		# around the triangle tip
		# -----------------------
		#--------------------
		#	below didn't work: tried to rotate the bottom left and
		#	right points of triangle accoridng to angle 
		#	of rotation from up vector to the target vector direction
		#--------------------
		#	draw upright triangle with same tip
		#	notice, + th for y point because of pygame's coordinate system

		# tt = pg.Vector2(p1)
		# tbl = pg.Vector2(tt.x - tw, tt.y + th)	#	triangle bottom left
		# tbr = pg.Vector2(tt.x + tw, tt.y + th)	#	triangle bottom right

		#	Now, find angle of rotation in rads
		# vect_up = pg.Vector2(0, 1)	#	triangle up vector
		# vect_target = pg.Vector2(p1) - pg.Vector2(p0)
		# k = vect_up.dot(vect_target)
		# theta = math.acos(k / (vect_up.magnitude() * vect_target.magnitude()))
		# print("Theta as degrees: ", k * (180 / math.pi))
		# #	get the vectors tbl and tbr with tt as the origin
		# #	normalize
		# v_tbl = pg.Vector2(tbl.x - tt.x, tbl.y - tt.y).normalize()
		# v_tbr = pg.Vector2(tbr.x - tt.x, tbr.y - tt.y).normalize()
		# v_tbl.rotate_ip_rad(theta)
		# v_tbr.rotate_ip_rad(theta)
		# #	get the final point of tbl and tbr
		# #	by starting from the tip point, tt and moving
		# #	in direction v_tbl, v_tbr, respoectively
		# #	over distance tw
		# tbl = tt + v_tbl * tw
		# tbr = tt + v_tbr * tw
		# pg.draw.polygon(self.app.screen, col, [
		# 	(tt.x, tt.y), (tbl.x, tbl.y), (tbr.x, tbr.y)
		# 	], width=0)


		#----------------------
		#	Try 2:
		#	Instead of drawing an upright triangle
		#	and then rotating it
		#	just draw a triangle directly from
		#	the target vector's direction
		#	And get the left and right corners of the
		#	triangle by using its normal
		#---------------------
		#	let the triangle tip start from the target point, p1
		#	and move in its direction but forward by a small amount
		tt = pg.Vector2(p1) + (pg.Vector2(p1) - pg.Vector2(p0)).normalize() * 10.0 #	triangle tip
		target_vect = pg.Vector2(p1) - pg.Vector2(p0)
		a = math.pi / 2.0  #	90degrees in rad
		target_normal =  target_vect.normalize().rotate_rad(a)
		tb = tt - target_vect.normalize() * th  	#	triangle bottom
		tbl = tb + target_normal * th 	#	triangle bottom left
		tbr = tb - target_normal * th  	#	triangle bottom right

		pg.draw.polygon(self.app.screen, col, [
			(tt.x, tt.y), (tbl.x, tbl.y), (tbr.x, tbr.y)
			], width=0)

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

		#	draw bezier path
		if t <= 1e-7:
			if self.max_length == 0 and len(self.bz_line_path) > 0:
				self.max_length = len(self.bz_line_path)
		else:
			if self.max_length == 0:
				self.bz_line_path.append((self.bz_point.x, self.bz_point.y))
			# print("BZ Line Path: ", len(self.bz_line_path))

		#	draw bezier curve
		self.bz_point.color = self.bz_col
		self.bz_point.draw(self.app.screen)
		if len(self.bz_line_path) > 1:
			pg.draw.lines(self.app.screen, self.bz_col,
				False, self.bz_line_path, 4)

		#  draw the derivative vectors
		vel_vec_mag_scaled = self.vel_vector.magnitude() * 0.2
		vel_vec_norm = self.vel_vector.normalize()
		vel_draw_vec = pg.Vector2(self.bz_point.x, self.bz_point.y) +\
			vel_vec_norm *  vel_vec_mag_scaled
		self.draw_arrow(
				(self.bz_point.x, self.bz_point.y),
				(vel_draw_vec.x, vel_draw_vec.y),
				(255, 0, 0))

		acc_vec_mag_scaled = self.acc_vector.magnitude() * 0.05
		acc_vec_norm = self.acc_vector.normalize()
		acc_draw_vec = pg.Vector2(self.bz_point.x, self.bz_point.y) +\
			acc_vec_norm * acc_vec_mag_scaled
		self.draw_arrow(
				(self.bz_point.x, self.bz_point.y),
				(acc_draw_vec.x, acc_draw_vec.y),
				(196, 196, 255))

		jerk_vec_mag_scaled = self.jerk_vector.magnitude() * 0.01
		jerk_vec_norm = self.jerk_vector.normalize()
		jerk_draw_vec = pg.Vector2(self.bz_point.x, self.bz_point.y) +\
			jerk_vec_norm * jerk_vec_mag_scaled
		self.draw_arrow(
				(self.bz_point.x, self.bz_point.y),
				(jerk_draw_vec.x, jerk_draw_vec.y),
				(255, 0, 255))

class BezierCurvature:
	"""
		Demonstrating a property of curves called
		Curvature (K).
		It can be expressed by this formula for any kind of curve
		including Bezier curves:

		K = det(P', P'') / ||P'||**3

		P - formula for curve
		det - means the determinant
		P' - first order derivative of P | or the velocity of curve at a certain point
		P'' - second order derivative of P | or the acceleration of curve at a certain point

		Curvature roughly denotes how bent the curve is at any given point
		If the curvature is 0, the curve is flat
		If > 0 or < 0, the more tightly bent the curve is

		Unit of Curvature:
			radians/meter = K rad/m
			reciprocal radius = Km^-1: the reciprocal of the radius of the circle
			of the same curvature
		Hence, one can calculate the radius of a circle of the same curvature at that point.
		Now, since the curvature changes for every point of the curve, the result
		is an oscillating circle --- it oscillates in size. 

		The curvature changes sign after passing an inflexion point.
		But to ensure the radius being computed is accurate, use abs()
		At the inflexion point where the curvature, K, is zero, the oscillating
		circle is undefined because one cannot get the radius by doing r = 1.0 / K.
	"""
	def __init__(self, appRef):
		self.app = appRef
		self.g_rad = 10
		mw, mh = self.app.swidth, self.app.sheight
		yoffu, yoffd = 200, 170
		xoffu, xoffd = 200, 170
		self.points = [
			Point(mw//2 - xoffu, mh//2 + yoffu, self.g_rad),
			Point(mw//2 + xoffu, mh//2 + yoffu + 50, self.g_rad),
			Point(mw//2 + xoffu, mh//2 - yoffu - 50, self.g_rad),
			Point(mw//2 - xoffd, mh//2 - yoffd, self.g_rad)
		]
		self.ln_col = (255,) * 3
		self.bz_col = (255,) * 3 

		self.bz_point = Point(0, 0)
		self.bz_line_path = []
		self.hold_flag = False
		self.max_length = 0
		self.osc_center = pg.Vector2(0, 0)
		self.osc_rad = 0.0
		# self.vel_vector = pg.Vector2(0,0)
		# self.acc_vector = pg.Vector2(0,0)
		# self.jerk_vector = pg.Vector2(0,0)

	def update(self):
		t = math.sin(self.app.time * 0.5) * 0.5 + 0.5
		pt = pg.Vector2(0, 0)
		p0 = pg.Vector2(self.points[0].x, self.points[0].y)
		p1 = pg.Vector2(self.points[1].x, self.points[1].y)
		p2 = pg.Vector2(self.points[2].x, self.points[2].y)
		p3 = pg.Vector2(self.points[3].x, self.points[3].y)
		#	the cubic bezier point
		pt = p0 * (-(t ** 3) + 3 * (t ** 2) - 3 * t + 1) +\
			p1 * ( 3 * (t ** 3) - 6 * (t ** 2) + 3 * t) +\
			p2 * (-3 * (t ** 3) + 3 * (t ** 2)) +\
			p3 * t ** 3
		self.bz_line_path.append((pt.x, pt.y))
		self.bz_point.x = pt.x
		self.bz_point.y = pt.y

		#	solve for velocity vector -- first order derivative
		#	it is tangent to the curve
		vel_vect = p0 * (-3 * (t ** 2) + 6 * t - 3) +\
			p1 * (9 * (t ** 2) - 12 * t + 3) +\
			p2 * (-9 * (t ** 2) + 6 * t) +\
			p3 * 3 * (t ** 2)

		#	solve for acceleration vector -- second order derivative
		acc_vector = p0 * (-6 * t + 6) +\
			p1 * (18 * t - 12) +\
			p2 * (-18 * t + 6) +\
			p3 * 6 * t

		"""
			Determinant of a matrix formed from two vectors
			v1 = (a, b) and v2 = (c, d)
			mat =   [a c
					 b d] 
			det(mat) = a * d - b * c
		"""
		det = vel_vect.x * acc_vector.y - vel_vect.y * acc_vector.x
		kappa = det / vel_vect.magnitude() ** 3
		if (kappa != 0):
			#	abs is essential
			# print("OSC Rad without abs: ", 1.0/kappa)
			self.osc_rad = abs(1.0/kappa)

		norm_vect = vel_vect.normalize().rotate_rad(math.pi / 2.0)

		self.osc_center = pt - norm_vect * self.osc_rad
		#	solve for jerk vector -- third order derivative
		# self.jerk_vector = p0 * -6 +\
		# 	p1 * 18 + p2 * -18 + p3 * 6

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

		#	draw bezier path
		if t <= 1e-7:
			if self.max_length == 0 and len(self.bz_line_path) > 0:
				self.max_length = len(self.bz_line_path)
		else:
			if self.max_length == 0:
				self.bz_line_path.append((self.bz_point.x, self.bz_point.y))

		#	draw bezier curve
		self.bz_point.color = self.bz_col
		self.bz_point.draw(self.app.screen)
		if len(self.bz_line_path) > 1:
			pg.draw.lines(self.app.screen, self.bz_col,
				False, self.bz_line_path, 4)

		#	draw the oscillating circle
		pg.draw.circle(self.app.screen, (255,)*3,
			self.osc_center, self.osc_rad, width=3)

		#	draw the radius line
		pg.draw.line(self.app.screen, (255,)*3,
			(self.bz_point.x, self.bz_point.y),
			self.osc_center, width=2)
		pg.draw.circle(self.app.screen, (255,)*3,
			self.osc_center, 5)

class App:
	def __init__(self, title:str, width: int, height: int):
		self.swidth, self.sheight = width, height 
		self.screen = pg.display.set_mode((self.swidth, self.sheight))
		self.clock = pg.time.Clock()
		self.title = title
		self.time = 0

		self.demonstrations = [
			BezierRoad(self),
			BezierDerivatives(self),
			BezierCurvature(self)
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


if __name__ == "__main__":
	App("Derivatives of Bezier Curves", 1200, 675).run()