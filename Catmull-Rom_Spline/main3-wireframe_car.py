"""
	Utilizes the splines as a path for a wireframe car model
	and moves it around the spline path like in a race track
"""
"""
	Explores the second episode of 
	"Programming and Using Splines"

	Here, the goal is to make the arrow
	move along the path at a constant speed,
	not relying on the t value, as this t value
	makes the arrow move at different speeds
	across paths of different lengths and with
	tight bends.

	It is gotten by calculating the length of the line segment
"""

import pygame as pg
from pygame.math import Vector2
import math 
import sys
# import random as rnd


class Point:
	def __init__(self, x: float, y: float, rad: int=10, col: tuple[int, int, int] = (255, 255, 255)):
		self.x, self.y = x, y
		self.length = 0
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


class SplineRace():
	def __init__(self, appRef):
		pg.init()
		self.app = appRef
		self.g_rad = 12
		self.points = []
		self.init_circular_points()
		self.car_model = self.init_car_model()

		self.spline_path = []
		self.arrow = Point(0, 0, self.g_rad, col=(255, 0, 0))
		self.arrow_t = 0.0  # as fmarker
		self.arrow_offset = 0.0
		self.total_spline_length = 0
		self.arrow_grad = Vector2(0,0)

		self.now = 0
		self.looped = True
		self.font = pg.font.SysFont('Verdana', 12)
		self.point_lab = pg.font.SysFont('Consolas', 15, bold=True)
		self.length_render = [] #	list of each point's render
		self.ronce = True

	def init_car_model(self):
		verts = [
			(1, 1), (1, 3), (3, 0),
			(0, -3), (-3, 0), (-1, 3),(-1, 1)
		]
		return [Vector2(v) for v in verts]

	def init_circular_points(self):
		num = 10
		dtheta = (360 / num) * (math.pi / 180)
		radius = 150
		centre = self.app.swidth // 2, self.app.sheight // 2
		for i in range(num):
			self.points.append(
				Point(centre[0] + radius * math.sin(i * dtheta),
					centre[1] + radius * math.cos(i * dtheta),
					rad=self.g_rad)
				)


	def get_spline_point(self, t)->Vector2:
		if self.looped:
			p1idx = math.floor(t)	#	now p1
			p2idx = (p1idx + 1) % len(self.points) 
			p3idx = (p2idx + 1) % len(self.points)
			p0idx = p1idx - 1 if p1idx > 1 else len(self.points) - 1 
		else:
			p1idx = math.floor(t) + 1
			p2idx = p1idx + 1
			p3idx = p2idx + 1
			p0idx = p1idx - 1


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

		#	should make to move faster due to using distance
		speed = 70.0 #5.0

		if keys[pg.K_a]:
			self.arrow_t -= speed * elapsed

		if keys[pg.K_d]:
			self.arrow_t += speed * elapsed

		#	Now checking against using the spline's total distance 
		if self.arrow_t >= self.total_spline_length:
			self.arrow_t -= self.total_spline_length
		if self.arrow_t < 0.0:
			self.arrow_t += self.total_spline_length

	def get_spline_gradient(self, t)->Vector2:
		p1idx = math.floor(t)	#	now p1
		p2idx = (p1idx + 1) % len(self.points) 
		p3idx = (p2idx + 1) % len(self.points)
		p0idx = p1idx - 1 if p1idx > 1 else len(self.points) - 1 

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

		tb: Vector2 = tt - orientation * th #	triangle bottom
		# rotate tangent/orientation by 90 to get normal
		normal = orientation.rotate_rad(math.pi / 2.0).normalize()
		tbl: Vector2 = tb + normal * thw
		tbr: Vector2 = tb - normal * thw

		# print("TT, TBL, TBR:", tt, tbl, tbr)

		pg.draw.polygon(self.app.screen, col, [
			(tt.x, tt.y), (tbl.x, tbl.y), (tbr.x, tbr.y)
			], width=4)
		

	def calculate_segment_length(self, node:int):
		length: float = 0.0
		step_size: float = 0.001;

		old_point = self.get_spline_point(node)
		new_point = Vector2() 

		t = 0
		while t < 1.0:
			new_point = self.get_spline_point(float(node) + t)
			length += (new_point-old_point).length()
			old_point = new_point
			t += step_size

		return length

	def get_normalised_offset(self, p: float):
		idx = 0
		#	this looks at the whole number part
		while p > self.points[idx].length:
			p -= self.points[idx].length 
			idx += 1

		#	the fractional part is the offset
		if p <= 0:
			return 0
		return float(idx) + (p / self.points[idx].length)

	def draw_wireframe(self,
			model: list[Vector2],
			tipPos: Vector2,
			orientation: Vector2,
			col=(255, 0, 255), upright=False):
		# centre = Vector2(self.app.swidth // 2, self.app.sheight // 2)
		centre = tipPos
		scale = 7.0
		#	offset the vertices to be around centre
		#	scale the vertices' distance
		model = [centre + (scale * v) for v in model]
		if upright:
			# print("Model Length: ", len(model))
			# print("Model: ", model)
			#	draw lines
			pg.draw.lines(self.app.screen,
				col, True, model, 4)
			return


		############################
		#	When determining theta,
		#	by getting angle between two vectors
		#	especially seeing that the operation
		#	being done is `angle_to`, showing
		#	that direction matters, it is a
		#	must to consider that direction indeed
		#	matters.
		#	Hence why below, because I was using
		#	the `right_vector`, and angle to
		#	the orientation, I was always getting
		#	the wrong rotation and direction
		#
		#	Also, using `math.acos(right_vect.dot(orientation) / (right_vect.length() * orientation.length()))`
		#	is also not the best.
		#
		#	Even when I switched to using the `up_vect`,
		#	finding the angle between the vectors using the
		#	above-like formula, `math.acos(orientation.dot(up_vect))`
		#	did not work properly all the time. (You can test this by
		#	uncommenting that line)
		############################
		# theta: float = math.atan2(-orientation.y , orientation.x)
		# right_vect = Vector2(1.0, 0.0)
		# dtheta = right_vect.angle_to(orientation) * (math.pi / 180)
		# dtheta = math.acos(right_vect.dot(orientation) / (right_vect.length() * orientation.length()))

		#	Use up vector since model is originally upright
		up_vect = Vector2(0.0, 1.0)

		#	doesn't work properly
		# dtheta = math.acos(orientation.dot(up_vect))

		#	best way
		dtheta = up_vect.angle_to(orientation) * (math.pi / 180.0)

		
		#	transform model's points:
		model = [centre - (mp - centre).rotate_rad(dtheta) for mp in model]

		#	draw lines
		pg.draw.lines(self.app.screen,
			col, True, model,
			4)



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

		#	arrow position
		#	this get's the arrow's normalised position
		self.arrow_offset: float = self.get_normalised_offset(self.arrow_t)
		at: Vector2 = self.get_spline_point(self.arrow_offset)
		self.arrow.x = at.x
		self.arrow.y = at.y
		self.arrow_grad = self.get_spline_gradient(self.arrow_offset).normalize()


	def draw(self):
		self.update()

		if len(self.spline_path) > 0:
			pg.draw.lines(self.app.screen, (255,)*3,
				False, self.spline_path, 3)

		self.ronce = True if hold_point(self.points, self.g_rad) else self.ronce

		if self.ronce:
			self.length_render.clear()
			self.total_spline_length = 0

		for pidx, point in enumerate(self.points):
			if self.ronce:
				point.length = self.calculate_segment_length(pidx)
				#	draw point length
				self.length_render.append(self.font.render(
						f"{point.length: .4f}", True,
						pg.Color("white"), pg.Color("black"),
						)
					)
				self.total_spline_length += point.length
			# draw point index
			self.app.screen.blit(
				self.point_lab.render(f"{pidx}", True,
					(255, 255, 0),(0,)*3),
					(point.x - point.radius//2,
					point.y - point.radius//2)
				)
			#	draw point length
			self.app.screen.blit(self.length_render[pidx], (point.x, point.y - point.radius * 2))
			#	draw point
			point.draw(self.app.screen)

		self.ronce = False

		#	draw arrow
		# self.draw_arrow(
		# 	Vector2(self.arrow.x, self.arrow.y),
		# 	self.arrow_grad, col=(255, 0, 0)
		# 	)
		# self.arrow.draw(self.app.screen)
		self.draw_wireframe(
			self.car_model,
			Vector2(self.arrow.x, self.arrow.y),
			self.arrow_grad, col=(255, 0, 0)
			)

		norm_dist = self.font.render(f"Norm (dist): {self.arrow_offset: .4f}",
			True, (255,)*3, (0,)*3)
		real_dist = self.font.render(f"Real (t): {self.arrow_t: .2f}",
			True, (255,)*3, (0,)*3)
		spline_dist = self.font.render(f"Total Spline Length: {self.total_spline_length}",
			True, (255,)*3, (0,)*3)
		self.app.screen.blit(
			norm_dist, (0, 0)
			)
		self.app.screen.blit(
			real_dist, (0, 30)
			)
		self.app.screen.blit(
			spline_dist, (0, 60)
			)


class App:
	def __init__(self, title:str, width: int, height: int):
		self.swidth, self.sheight = width, height 
		self.screen = pg.display.set_mode((self.swidth, self.sheight))
		self.clock = pg.time.Clock()
		self.title = title
		self.time = 0

		self.demonstrations = [
			SplineRace(self),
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
	App("Wireframes and Tracks", 1200, 675).run()