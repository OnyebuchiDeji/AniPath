##	Date: 05-03-2026


#	How To Run:
1.	Create virtual environment in chosen directory: `python -m venv .venv` --- from command line
2.	Activate virtual environment: `.venv\Scripts\activate.bat`
3.	Install requirements: `pip install -r requirements.txt`
4.	Run chosen scripts:	`python <script_name`, from the below scripts:
	-	`main1-drawing_beziers.py`
	-	`main2-bezier_derivatives.py`
	-	`main3-bezier_bounding_box.py`
	-	`main4-bezier_length.py`
5.	Within each script is an App class.
	-	Each App class had a member variable, a list called `demonstrations`.
	-	Each demonstration explores a concept being investigated concerning Bezier Curves.
	-	In the `draw` method of App, change the index value
	for the `self.demonstration[idx]` member to view the
	concept being explored by that demonstration class


##	References

Freya, H. (2021), "The Beauty of Bezier Curves". Aug 10, [Youtube]. Available at: https://www.youtube.com/watch?v=aVwxzDHniEw

<!-- The Coding Train, (2021), "Bezier Curves (Coding Challenge 163)", Aug 22 [Youtube]. Available at: https://www.youtube.com/watch?v=enNfb6p3j_g -->

Javidx9 (2017), "Programming & Using Splines - Part#1". Aug 6 [Youtube]. Available at: https://www.youtube.com/watch?v=9_aJGUTePYo&t=1089s

Javidx9 (2017), "Programming & Using Splines - Part#2". Sep 25 [Youtube]. Available at: https://www.youtube.com/watch?v=DzjtU4WLYNs