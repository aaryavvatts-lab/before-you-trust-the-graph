"""Runs the student notebook and saves the finished copy for teachers, with a description on every graph.
Needs nbconvert, which comes with jupyter. Usage, from the lesson folder: python build_teacher_copy.py"""
import nbformat
from nbclient import NotebookClient
from nbconvert import HTMLExporter
ALT = ['First look. Two columns of dots. Every active dot is below every passive dot. The means are 0.085 and 0.216.',
       'No brain. The line for random numbers falls from left to right as pieces are added. Active people sit at the low right end and passive people sit higher, near the middle.',
       'Equal pieces. With 22 pieces for everyone, both columns moved up and they overlap. The means are 0.258 and 0.266.',
       'Before any AI use. The two columns overlap almost completely. Both means are 0.345.',
       'Alpha power with eyes open and eyes closed. One line for each of 15 people, and all 15 lines go up.']
nb = nbformat.read('student_notebook.ipynb', 4); NotebookClient(nb, timeout=300, kernel_name='python3').execute()
html, _ = HTMLExporter().from_notebook_node(nb); gap = 'alt="No description has been provided for this image"'
assert html.count(gap) == len(ALT), html.count(gap)
for a in ALT: html = html.replace(gap, f'alt="{a}"', 1)
html = html.replace('<title>Notebook</title>', '<title>Before You Trust the Graph: finished copy for teachers</title>')
open('teacher_notebook_with_answers.html', 'w').write(html)
