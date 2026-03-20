import sys
import os
import time
import pygame
import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton,
    QListWidget, QLabel, QHBoxLayout, QSlider,
    QListWidgetItem, QFrame, QStackedWidget, QSizePolicy,
    QGraphicsOpacityEffect
)
from PyQt5.QtCore import Qt, QTimer, QSize, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QPainter, QColor, QLinearGradient, QFont, QPen, QBrush, QPixmap, QImage, QIcon, QPainterPath
from PyQt5.QtSvg import QSvgRenderer

# -------- SETTINGS --------
MUSIC_FOLDER = "music"
RECORDINGS_FOLDER = "recordings"
DATA_FOLDER = "data"
SAMPLE_RATE = 44100

os.makedirs(RECORDINGS_FOLDER, exist_ok=True)

import base64 as _b64
_SHUFFLE_PNG_B64 = "PHN2ZyB2ZXJzaW9uPSIxLjEiIGlkPSJMYXllcl8xIiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHhtbG5zOnhsaW5rPSJodHRwOi8vd3d3LnczLm9yZy8xOTk5L3hsaW5rIiB4PSIwcHgiIHk9IjBweCIKCSB3aWR0aD0iMTAwJSIgdmlld0JveD0iMCAwIDUwMCA1MDAiIGVuYWJsZS1iYWNrZ3JvdW5kPSJuZXcgMCAwIDUwMCA1MDAiIHN0eWxlPSJiYWNrZ3JvdW5kOnRyYW5zcGFyZW50OyIgeG1sOnNwYWNlPSJwcmVzZXJ2ZSI+Cgo8cGF0aCBmaWxsPSIjRkZGRkZGIiBvcGFjaXR5PSIxLjAwMDAwMCIgc3Ryb2tlPSJub25lIiAKCWQ9IgpNMTIzLjQxNjY1Niw1MDEuMDAwMDAwIAoJQzEyMi4yODIxNjYsNDk5Ljc3NDQxNCAxMjEuNzg4NDI5LDQ5OC4zMjI5MDYgMTIwLjgxMzgyMCw0OTcuMzU2MjMyIAoJQzk1LjUwNDA0NCw0NzIuMjUyMzE5IDcwLjExNjMxOCw0NDcuMjI2OTkwIDQ0LjgxNzA4NSw0MjIuMTEyNDg4IAoJQzM5Ljg0OTc2Miw0MTcuMTgxNDg4IDM1LjE5MTE0Myw0MTEuOTM5NTE0IDMwLjQzNzgwNyw0MDYuODkxNTQxIAoJQzYyLjAxMzcwMiwzNzUuMzIwMzc0IDkzLjM0NDg1NiwzNDMuOTkzOTI3IDEyNC40NTEwOTYsMzEyLjg5MjMzNCAKCUMxMjkuMTc4ODc5LDMxNy44MDk5OTggMTMzLjk2Mjk5NywzMjIuNzg2MjU1IDEzOS4zNDEyOTMsMzI4LjM4MDU4NSAKCUMxMTcuNjQzMjY1LDM1MC4wMDAxMjIgOTUuMDU3MzIwLDM3Mi41MDQzMzMgNzEuNzE1MjAyLDM5NS43NjIwMjQgCglDNzMuNzY2MzczLDM5NS45MTI4MTEgNzQuNjgxNDE5LDM5Ni4wMzc2MjggNzUuNTk2NjgwLDM5Ni4wMzkxODUgCglDMTcyLjkxMzk3MSwzOTYuMjAyNTQ1IDI3MC4yMzE3MjAsMzk2LjU0MjIwNiAzNjcuNTQ4MDY1LDM5Ni4yOTg1NTMgCglDMzgxLjE0NzI0NywzOTYuMjY0NTI2IDM5My45NTg4OTMsMzkxLjQ4MzQ5MCA0MDYuMDM5ODg2LDM4NC40NDU0MDQgCglDNDE4LjQzNjc5OCwzNzcuMjIzMjY3IDQyOC4wMDAzOTcsMzY3LjY5MDg4NyA0MzUuMDU1MjM3LDM1NS40NzgzOTQgCglDNDQwLjk0MTg5NSwzNDUuMjg4MTQ3IDQ0NS4wNjY5NTYsMzM0LjM1NDMwOSA0NDUuMTkzNjA0LDMyMi40NTg5NTQgCglDNDQ1LjQ0MTEwMSwyOTkuMjA2MzI5IDQ0NS4yNjYyMzUsMjc1Ljk0OTIxOSA0NDUuMjY2MjM1LDI1Mi4zNDU2MTIgCglDNDUzLjAyNDM1MywyNTIuMzQ1NjEyIDQ1OS42MDc4ODAsMjUyLjM0NTYxMiA0NjYuOTA0MDIyLDI1Mi4zNDU2MTIgCglDNDY2LjkwNDAyMiwyNTMuODY5NTUzIDQ2Ni45MDQxNzUsMjU1LjYyMDU0NCA0NjYuOTAzOTYxLDI1Ny4zNzE1MjEgCglDNDY2LjkwMTQ1OSwyNzcuNzA0ODM0IDQ2Ni44NTA4OTEsMjk4LjAzODI2OSA0NjYuOTEzMDg2LDMxOC4zNzEzNjggCglDNDY2Ljk1NTU2NiwzMzIuMjYzNDU4IDQ2My42NDY5MTIsMzQ1LjI3OTg0NiA0NTcuODkxNDE4LDM1Ny45MDQ3NTUgCglDNDQ3LjI1ODM5MiwzODEuMjI4NzI5IDQyOS44NzUyNzUsMzk3LjY0NjE0OSA0MDcuMTQ1OTA1LDQwOC43NzA2NjAgCglDMzk2LjQxNTI1Myw0MTQuMDIyNjE0IDM4NC45MzM2ODUsNDE2Ljg3MTQ2MCAzNzMuMDUyMzM4LDQxNi45Mjc1ODIgCglDMjc0LjEyNDUxMiw0MTcuMzk0OTU4IDE3NS4xOTU3NTUsNDE3LjY3MDAxMyA3Ni4yNjcyODgsNDE4LjAwMjY1NSAKCUM3NS4xNTEzMTQsNDE4LjAwNjQwOSA3NC4wMzUzMjQsNDE4LjAwMzExMyA3Mi44NjE0MTIsNDE4LjAwMzExMyAKCUM5NS40NTEwNzMsNDQwLjgyMzQyNSAxMTcuODM5MTM0LDQ2My40NDAwOTQgMTQwLjY1Mjg5Myw0ODYuNDg2Nzg2IAoJQzEzNi4wMDA5OTIsNDkxLjM5Njc5MCAxMzEuNzE1MTk1LDQ5NS45MjAzNDkgMTI3LjcxNDcwNiw1MDAuNzIxOTg1IAoJQzEyNi42MTExMDcsNTAxLjAwMDAwMCAxMjUuMjIyMjIxLDUwMS4wMDAwMDAgMTIzLjQxNjY1Niw1MDEuMDAwMDAwIAp6Ii8+CjxwYXRoIGZpbGw9IiNGRkZGRkYiIG9wYWNpdHk9IjEuMDAwMDAwIiBzdHJva2U9Im5vbmUiIAoJZD0iCk0zNzguNTgzMzEzLDEuMDAwMDA1IAoJQzM3OS42MDI1MDksMi4xMDcxMjkgMzc5Ljk4NTMyMSwzLjQzMzM0MSAzODAuODM5MzI1LDQuMjg5NjUyIAoJQzQxMC4yNTUyNDksMzMuNzg1NzgyIDQzOS43MTM0MDksNjMuMjM5Nzg0IDQ2OS4xNzkxOTksOTIuNjg2MDk2IAoJQzQ3MC4yMDc3OTQsOTMuNzE0MDM1IDQ3MS4zNzU5MTYsOTQuNjAyMjk1IDQ3Mi44NDI5ODcsOTUuODcwMTg2IAoJQzQ0MS40NjAyMzYsMTI3LjM0MjkwMyA0MDkuOTM0OTY3LDE1OC45NTg1NzIgMzc4LjQzMjU4NywxOTAuNTUxMjU0IAoJQzM3Mi40NzY3MTUsMTg0LjQwNjY5MyAzNjcuNjY5MDA2LDE3OS40NDY2NTUgMzYyLjcwNTEwOSwxNzQuMzI1NTAwIAoJQzM4NC45MjQ3NDQsMTUyLjE4MDUxMSA0MDcuNjMzMzYyLDEyOS41NDgyMDMgNDMxLjI5MDQzNiwxMDUuOTcwNjA0IAoJQzQyNC44MDk1NzAsMTA1Ljk3MDYwNCA0MTkuODA1MzI4LDEwNS45Nzc4NDQgNDE0LjgwMTA4NiwxMDUuOTY5NTI4IAoJQzMyMS44MzM1ODgsMTA1LjgxNTA0OCAyMjguODY1OTk3LDEwNS41NTEwNzkgMTM1Ljg5ODU5MCwxMDUuNTk3MjYwIAoJQzExOC4xNjU3NzEsMTA1LjYwNjA2NCAxMDIuMzI3Mjc4LDExMS45NTUzNTMgODguMDUwMTEwLDEyMi41MzI2NzcgCglDNzQuNzc1MDc4LDEzMi4zNjc1NjkgNjYuMDA0ODYwLDE0NS4zNjMxMjkgNjAuNTc2MzY2LDE2MC42NjM2MDUgCglDNTguNjY5MTQ0LDE2Ni4wMzkyMTUgNTcuNDE3OTgwLDE3MS44NjE2NzkgNTcuMTA4NDEwLDE3Ny41NDc2NjggCglDNTYuMzQ4MDk1LDE5MS41MTI3NzIgNTYuMjIxNzcxLDIwNS41MTU4NTQgNTYuMDA5NzA4LDIxOS41MDYyMTAgCglDNTUuODU3OTU2LDIyOS41MTc2MDkgNTUuOTgwMjEzLDIzOS41MzMxMjcgNTUuOTgwMjEzLDI0OS43Njg5NjcgCglDNDguNzM5MzMwLDI0OS43Njg5NjcgNDIuMTU5OTY2LDI0OS43Njg5NjcgMzUuMTAzOTk2LDI0OS43Njg5NjcgCglDMzUuMTAzOTk2LDI0My4zNDkzMDQgMzUuMTA0MTQ5LDIzNy4wNjc0NTkgMzUuMTAzOTY2LDIzMC43ODU1OTkgCglDMzUuMTAzNTAwLDIxNC45NTM2NzQgMzUuMDk5MjM5LDE5OS4xMjE3MzUgMzUuMTAzNDEzLDE4My4yODk4MTAgCglDMzUuMTA3MTAxLDE2OS4yOTczMDIgMzguNTc3NDM4LDE1Ni4xODM4NTMgNDQuNDU1MDY3LDE0My41MDY3MTQgCglDNTUuMDcyNjIwLDEyMC42MDYyOTMgNzIuMDY0Mjg1LDEwNC4xOTc4MjMgOTQuNjQxNzMxLDkzLjQ1ODI5MCAKCUMxMDUuNjg4MDgwLDg4LjIwMzgxOSAxMTcuNDM3ODI4LDg1LjA4Mzk2MSAxMjkuNzQzMTc5LDg1LjAzNDUyMyAKCUMyMjguNjYzNDIyLDg0LjYzNzA4NSAzMjcuNTg0MDE1LDg0LjMzMjcyNiA0MjYuNTA0NTE3LDg0LjAwMDI2NyAKCUM0MjcuMzM0MTk4LDgzLjk5NzQ3NSA0MjguMTYzODc5LDgzLjk5OTkxNiA0MzAuMTE2MzAyLDgzLjk5OTkxNiAKCUM0MjguMzU4MjQ2LDgyLjE5MDIwMSA0MjcuMTkyNDc0LDgwLjk1ODE2OCA0MjUuOTkyODI4LDc5Ljc2MDAxMCAKCUM0MDUuODMwNzgwLDU5LjYyMjkyOSAzODUuNzUyMzE5LDM5LjQwMDU4NSAzNjUuNDE1NzcxLDE5LjQ0MTIwMiAKCUMzNjEuODc5MzMzLDE1Ljk3MDMwMyAzNjEuOTU3NTIwLDEzLjg5NDQ4NSAzNjUuNTQyNTQyLDEwLjgyMzQyOSAKCUMzNjguODA2OTE1LDguMDI3MDIxIDM3MS41ODYwNjAsNC42NjQxMjIgMzc0LjI4OTU1MSwxLjI3NTQ2NCAKCUMzNzUuMzg4ODg1LDEuMDAwMDAwIDM3Ni43Nzc4MDIsMS4wMDAwMDAgMzc4LjU4MzMxMywxLjAwMDAwNSAKeiIvPgo8L3N2Zz4="
_REPEAT_PNG_B64  = "PHN2ZyB2ZXJzaW9uPSIxLjEiIGlkPSJMYXllcl8xIiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHhtbG5zOnhsaW5rPSJodHRwOi8vd3d3LnczLm9yZy8xOTk5L3hsaW5rIiB4PSIwcHgiIHk9IjBweCIKCSB3aWR0aD0iMTAwJSIgdmlld0JveD0iMCAwIDUwMCA1MDAiIGVuYWJsZS1iYWNrZ3JvdW5kPSJuZXcgMCAwIDUwMCA1MDAiIHN0eWxlPSJiYWNrZ3JvdW5kOnRyYW5zcGFyZW50OyIgeG1sOnNwYWNlPSJwcmVzZXJ2ZSI+CgoKPHBhdGggZmlsbD0iI0ZGRkZGRiIgb3BhY2l0eT0iMS4wMDAwMDAiIHN0cm9rZT0ibm9uZSIgCglkPSIKTTEuMDAwMDAwLDEyNi40NjY4NTggCglDMS4zODQ1NTcsMTI2LjA2OTYyNiAyLjA0MjQ2OSwxMjYuMzA0NTUwIDIuMTE0NjA0LDEyNi4xODUyNzIgCglDNi41Mjk1ODUsMTE4Ljg4MzkxMSAxMy4xMTg3NzAsMTE3LjY2MjgxOSAyMS4xODM0NTUsMTE3Ljk0MjY0MiAKCUMzNy42NTIxOTEsMTE4LjUxNDA2MSA1NC4xNjc2NDgsMTE4LjUyMTIxMCA3MC42NDAwNjAsMTE4LjAwMzU2MyAKCUM5MC41MTc3MzEsMTE3LjM3ODg5MSAxMDkuNTg5MDczLDEyMS4wMTMyODMgMTI3LjkxMTg5NiwxMjguMTU4MTI3IAoJQzE0MC42OTc3ODQsMTMzLjE0Mzg3NSAxNTIuOTY0OTM1LDEzOS42NTAyMDggMTYzLjA5NDU0MywxNDkuMTA3OTg2IAoJQzE3OC42NDc0NzYsMTYzLjYyOTQ0MCAxOTMuNzQ2MDc4LDE3OC42Mzg3NDggMjA4Ljk4NjQyMCwxOTMuNDkzNDIzIAoJQzIxOS41NzQxNzMsMjAzLjgxMzI0OCAyMzAuMTI4MDA2LDIxNC4xNjkwMzcgMjQwLjYwNDE0MSwyMjQuNjAxOTkwIAoJQzI1NS42NDAyMTMsMjM5LjU3NjA4MCAyNzAuNTczMDI5LDI1NC42NTM4MjQgMjg1LjU4NTE0NCwyNjkuNjUyMDM5IAoJQzI5OC4xMjE1NTIsMjgyLjE3NjgxOSAzMTAuNTc3NTc2LDI5NC43ODY0NjkgMzIzLjMxODIzNywzMDcuMTAwOTIyIAoJQzMzMi4xNTk2MDcsMzE1LjY0NjUxNSAzNDAuNzkwNTg4LDMyNC42MTI3MzIgMzUwLjYzMzg1MCwzMzEuODc1Mzk3IAoJQzM2OS42Mzc0ODIsMzQ1Ljg5NjcyOSAzOTEuNTAwNDI3LDM1Mi4xMjE2NzQgNDE1LjE0MjI3MywzNTIuMDA0OTc0IAoJQzQyNS4yNDM2MjIsMzUxLjk1NTEwOSA0MzUuMzQ1NDI4LDM1MS45OTY2NDMgNDQ3LjAyMTI3MSwzNTEuOTk2NjQzIAoJQzQ0MC4xNDE4NDYsMzQ1LjMwOTQxOCA0MzQuMjE2MDM0LDMzOS40Mjc0NjAgNDI4LjE1NDIzNiwzMzMuNjg5MDU2IAoJQzQyMS4zMTI5MjcsMzI3LjIxMjcwOCA0MjAuNDc4MzYzLDMxNi44NjQwNDQgNDI2LjQyNTM4NSwzMTAuNDM3ODM2IAoJQzQzMy4wMjYyNDUsMzAzLjMwNTA1NCA0NDMuMTY1NTg4LDMwMy4xNDk4NzIgNDUwLjMxNzY1NywzMTAuMjg5NzAzIAoJQzQ2Ny4wODg0NDAsMzI3LjAzMTg2MCA0ODMuNzY5MTY1LDM0My44NjQyNTggNTAwLjc0MzE2NCwzNjAuMzMwMDQ4IAoJQzUwMS4wMDAwMDAsMzY1LjM1NDkxOSA1MDEuMDAwMDAwLDM3MC43MDk4NjkgNTAxLjAwMDAwMCwzNzYuNTMyNDEwIAoJQzQ5OS42NDE4NDYsMzc3LjgzMjMwNiA0OTguMDU5Mjk2LDM3OC40Mzg2MjkgNDk2Ljk1OTI5MCwzNzkuNTMwODg0IAoJQzQ4MS4wMDE0NjUsMzk1LjM3NjE2MCA0NjUuMTA1ODk2LDQxMS4yODQxODAgNDQ5LjIwMDgzNiw0MjcuMTgyNTU2IAoJQzQ0MS40MTE2NTIsNDM0Ljk2ODQ0NSA0MzIuNzA2ODE4LDQzMy4yMjU2MTYgNDI2LjIyNjE5Niw0MjcuMDY3ODcxIAoJQzQxOS44NzU4ODUsNDIxLjAzMzk5NyA0MjAuMzY5NTA3LDQwOS41MDQ1NzggNDI2LjU4ODQ0MCw0MDMuOTM1NjM4IAoJQzQzMy4zNDkzNjUsMzk3Ljg4MTMxNyA0MzkuNTgwODExLDM5MS4yMzU3MTggNDQ2LjA0NjA4MiwzODQuODQ0OTcxIAoJQzQzNi42MzIzODUsMzg0Ljg0NDk3MSA0MjcuNjQ2NzU5LDM4NC45NjUwODggNDE4LjY2NjEwNywzODQuODA1MDU0IAoJQzQxMi4wNzI1MTAsMzg0LjY4NzU5MiA0MDUuMzkwMTA2LDM4NC43OTI1NzIgMzk4LjkxNzU3MiwzODMuNzQ1NjY3IAoJQzM4OC44NjYzNjQsMzgyLjExOTkzNCAzNzguODMzMDY5LDM4MC4wNTg0NzIgMzY5LjAyMTk0MiwzNzcuMzQ5NDg3IAoJQzM1NC4xNTY0NjQsMzczLjI0NDg3MyAzNDAuMjY5Mzc5LDM2Ni40OTg3NDkgMzI4LjQzNTYwOCwzNTYuNzAyOTExIAoJQzMxNS4yODE3NjksMzQ1LjgxNDMwMSAzMDIuNzc4MjI5LDMzNC4wNjMwMTkgMjkwLjY1NjY0NywzMjIuMDE4MDA1IAoJQzI0My42MjU5NDYsMjc1LjI4NDI3MSAxOTYuOTg1NTM1LDIyOC4xNTc1OTMgMTQ5LjkyNzEyNCwxODEuNDUxOTY1IAoJQzEzMy4yNjU1OTQsMTY0LjkxNTMyOSAxMTIuOTU3NTczLDE1NC40NzE4NzggODkuNjExMzgyLDE1MS41NTU4NDcgCglDNzYuMDAxODA4LDE0OS44NTU5NTcgNjIuMTA4NDM3LDE1MC4zNTg4MjYgNDguMzM4ODY3LDE1MC4wMzYxMzMgCglDNDAuNTEzMjg3LDE0OS44NTI3NTMgMzIuNjY1MTU3LDE0OS43MDA4NjcgMjQuODUzODUxLDE1MC4wODE3NTcgCglDMTUuNjkzMjM5LDE1MC41Mjg0MjcgNy4zNDY4NTEsMTQ5LjQ1NTEwOSAxLjI1NTE4MywxNDEuNjY2Njg3IAoJQzEuMDAwMDAwLDEzNi45Nzc5MDUgMS4wMDAwMDAsMTMxLjk1NTgxMSAxLjAwMDAwMCwxMjYuNDY2ODU4IAp6Ii8+CjxwYXRoIGZpbGw9IiNGRkZGRkYiIG9wYWNpdHk9IjEuMDAwMDAwIiBzdHJva2U9Im5vbmUiIAoJZD0iCk01MDEuMDAwMDAwLDE0MS41MzIwNTkgCglDNTAwLjQ5MTY2OSwxNDEuOTU1MjAwIDQ5OS43NDE4ODIsMTQxLjY2ODQyNyA0OTkuNTA5NTgzLDE0MS45MDAyMzggCglDNDg2LjgyOTI1NCwxNTQuNTUzMjk5IDQ3NC4xNzE0NDgsMTY3LjIyOTIxOCA0NjEuNTYyOTg4LDE3OS45NTM5MTggCglDNDU3LjQ4ODQwMywxODQuMDY2MDcxIDQ1My43NDUwNTYsMTg4LjUyMjE0MSA0NDkuNTE1OTkxLDE5Mi40NjIxNDMgCglDNDQxLjQ2NzE2MywxOTkuOTYwNzg1IDQyOC43MTQyMDMsMTk3LjQ4NjMyOCA0MjMuOTcwOTE3LDE4Ny43MTkxNzcgCglDNDIxLjM4NTQzNywxODIuMzk1NDAxIDQyMi42NTgzMjUsMTczLjk2NjgxMiA0MjYuODE2MjIzLDE2OS43MTQ5MzUgCglDNDMzLjA3MTY4NiwxNjMuMzE4MTE1IDQzOS4zOTk0NDUsMTU2Ljk5MjAyMCA0NDYuMjEyNjE2LDE1MC4xMTQ5NDQgCglDNDMzLjQ1NjUxMiwxNTAuMTE0OTQ0IDQyMS4yNDIxODgsMTQ5Ljg5ODk0MSA0MDkuMDM4MzYxLDE1MC4xNjUzMTQgCglDMzkwLjUxNjIzNSwxNTAuNTY5NjExIDM3My4xNjI0MTUsMTU1Ljc4NzI2MiAzNTcuMzk2MzAxLDE2NS4yNTA4MzkgCglDMzQ5LjAzODMwMCwxNzAuMjY3NzQ2IDM0MS4zMTkzMDUsMTc2LjYwMDI4MSAzMzQuMDk0MjM4LDE4My4xOTU5ODQgCglDMzIyLjY5MjkzMiwxOTMuNjA0MTcyIDMxMS45OTgyOTEsMjA0Ljc4MzQzMiAzMDAuOTA3OTU5LDIxNS41MzY2NTIgCglDMjk1LjYyMjA0MCwyMjAuNjYxODY1IDI5MC4yNTQ4ODMsMjIxLjgwMDczNSAyODQuMjE4MTQwLDIxOC44NTg5MzIgCglDMjc4LjM1NjQ0NSwyMTYuMDAyNDQxIDI3NC4zODIyMDIsMjExLjQ1NzM5NyAyNzQuMjQ4Nzc5LDIwNC4wOTcwNDYgCglDMjc0LjE0NTg0NCwxOTguNDE5MTQ0IDI3Ni4yNTA5NDYsMTk0LjI3MTM3OCAyODAuMDk5NzMxLDE5MC40NjUwNzMgCglDMjkxLjU4NTk5OSwxNzkuMTA1NTkxIDMwMi42NjU3MTAsMTY3LjMxNzk2MyAzMTQuNDUyNzU5LDE1Ni4yODM0NjMgCglDMzM0LjM0MTE4NywxMzcuNjY0ODQxIDM1Ny41MTM2NzIsMTI1LjM1MDEyMSAzODQuNDk1NTE0LDExOS44NjY1MTYgCglDNDAyLjYwNzYwNSwxMTYuMTg1NTM5IDQyMC43MjY0NDAsMTE3LjI4NTQ0NiA0MzguODg5Njc5LDExNy4xMzg1ODggCglDNDQxLjQ2OTk3MSwxMTcuMTE3NzIyIDQ0NC4wNTA1OTgsMTE3LjEzNTcxMiA0NDcuMTc0MjU1LDExNS45NjQ2NDUgCglDNDQwLjQzMDU0MiwxMDkuMzk2MDY1IDQzMy42NjE0MzgsMTAyLjg1MzMxMCA0MjYuOTUwNzE0LDk2LjI1MTE2NyAKCUM0MjEuMDIwOTk2LDkwLjQxNzQxOSA0MjAuNzA4MDY5LDgyLjA3NDY5OSA0MjYuMDU2MTUyLDc0LjY3Nzk0OCAKCUM0MjkuNjg1NjY5LDY5LjY1ODAxMiA0MzkuMDk4MjA2LDY3LjYwMzY0NSA0NDUuMjYwNDk4LDcxLjExMjE5OCAKCUM0NDkuMDYzOTA0LDczLjI3NzcxOCA0NTIuNTU0Nzc5LDc2LjIwMzk3MiA0NTUuNjkyMzgzLDc5LjI5MDQ3NCAKCUM0NjkuMjIxMDY5LDkyLjU5OTA2OCA0ODIuNTc3NjM3LDEwNi4wODI4NzggNDk1Ljk2NjYxNCwxMTkuNTMyOTgyIAoJQzQ5Ny41NTE1NzUsMTIxLjEyNTE5MSA0OTguOTUwNzc1LDEyMi45MDIzMjggNTAwLjcxODA0OCwxMjQuMjk2ODc1IAoJQzUwMS4wMDAwMDAsMTI5LjY4ODAzNCA1MDEuMDAwMDAwLDEzNS4zNzYwODMgNTAxLjAwMDAwMCwxNDEuNTMyMDU5IAp6Ii8+CjxwYXRoIGZpbGw9IiNGRkZGRkYiIG9wYWNpdHk9IjEuMDAwMDAwIiBzdHJva2U9Im5vbmUiIAoJZD0iCk0xLjAwMDAwMCwzNjAuNDY2ODU4IAoJQzEuODI4ODc0LDM1OS42NjA1NTMgMy4wMDkxMDUsMzU5LjU2MTQ2MiAzLjQzMTUyNCwzNTguOTQzOTcwIAoJQzcuMTAwMDQ4LDM1My41ODEyOTkgMTIuNDYwOTI3LDM1Mi4wMzkwOTMgMTguNTI0ODc2LDM1Mi4wMDA2NzEgCglDMzkuMTY5NTk0LDM1MS44Njk4MTIgNTkuODM0NTExLDM1Mi4yODIwNDMgODAuNDUzNzI4LDM1MS40OTM0NjkgCglDMTAyLjM5MjUwMiwzNTAuNjU0NDE5IDEyMi43MzQ3ODcsMzQzLjQ1Nzc5NCAxMzkuNTY1NTk4LDMyOS41MTcyNzMgCglDMTU1LjMyNzI3MSwzMTYuNDYyMzExIDE2OS43Nzk0NDksMzAxLjc1MTAzOCAxODQuMTM5NjE4LDI4Ny4xMTMwNjggCglDMTkwLjcxNDU2OSwyODAuNDEwOTE5IDIwNC44MDQzNjcsMjc5LjU1MjA5NCAyMTAuODM2MjI3LDI5MC41OTY1NTggCglDMjEzLjI4NDk1OCwyOTUuMDgwMjYxIDIxMi4wODM1NzIsMzA0LjUwMzcyMyAyMDguNDE1MjA3LDMwOC4yMjU1MjUgCglDMTk1LjI0NzUxMywzMjEuNTg0OTkxIDE4Mi44NTM4OTcsMzM1LjgyNjI5NCAxNjguNzY3MDQ0LDM0OC4xMzA3MDcgCglDMTUxLjIzNzEwNiwzNjMuNDQyNTM1IDEzMS4xMjQ4MzIsMzc0LjcwODMxMyAxMDcuOTk5Nzk0LDM4MC4wNTU1NDIgCglDOTQuNzc0MjY5LDM4My4xMTM3MzkgODEuNTEwODU3LDM4NC4wMDk2NzQgNjguMDE2Nzg1LDM4My45ODE2MjggCglDNTAuNTM0NTY5LDM4My45NDUzMTIgMzMuMDQ4NjQ5LDM4NC43ODE3MDggMTUuNTY5Nzc2LDM4NC42MjY5NTMgCglDMTAuNTkwMjE5LDM4NC41ODI4ODYgNi4xMDE4OTUsMzgxLjYyNDE3NiAzLjA0MjY0MSwzNzcuMjQ4NTY2IAoJQzIuNTk3MTkyLDM3Ni42MTE0NTAgMi4wNzExMzQsMzc2LjAzMDY0MCAxLjI5MTE4NCwzNzUuNzExOTE0IAoJQzEuMDAwMDAwLDM3MC45Nzc5MDUgMS4wMDAwMDAsMzY1Ljk1NTgxMSAxLjAwMDAwMCwzNjAuNDY2ODU4IAp6Ii8+Cjwvc3ZnPg=="

def _icon_from_b64(b64_str, display_size=24):
    data = _b64.b64decode(b64_str)
    renderer = QSvgRenderer(data)
    # Render at 4x device pixel ratio for crisp HiDPI icons
    scale = 4
    render_size = display_size * scale
    px = QPixmap(render_size, render_size)
    px.fill(Qt.transparent)
    painter = QPainter(px)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setRenderHint(QPainter.SmoothPixmapTransform)
    renderer.render(painter)
    painter.end()
    px.setDevicePixelRatio(float(scale))
    return QIcon(px)


def _make_dark_icon(b64_str, display_size=22):
    """Render SVG as a dark (near-black) icon for use on white backgrounds."""
    data = _b64.b64decode(b64_str)
    renderer = QSvgRenderer(data)
    scale = 4
    size = display_size * scale
    white_px = QPixmap(size, size)
    white_px.fill(Qt.transparent)
    p = QPainter(white_px)
    p.setRenderHint(QPainter.Antialiasing)
    p.setRenderHint(QPainter.SmoothPixmapTransform)
    renderer.render(p)
    p.end()
    dark_px = QPixmap(size, size)
    dark_px.fill(Qt.transparent)
    p2 = QPainter(dark_px)
    p2.setRenderHint(QPainter.Antialiasing)
    p2.setCompositionMode(QPainter.CompositionMode_Source)
    p2.drawPixmap(0, 0, white_px)
    p2.setCompositionMode(QPainter.CompositionMode_SourceIn)
    p2.fillRect(0, 0, size, size, QColor("#1a1a2a"))
    p2.end()
    dark_px.setDevicePixelRatio(float(scale))
    return QIcon(dark_px)


def extract_cover_art(filepath):
    try:
        from mutagen.mp3 import MP3
        from mutagen.id3 import ID3
        from mutagen.flac import FLAC
        from mutagen.mp4 import MP4
        ext = os.path.splitext(filepath)[1].lower()
        if ext == ".mp3":
            tags = ID3(filepath)
            for tag in tags.values():
                if hasattr(tag, 'data') and hasattr(tag, 'mime'):
                    img = QImage()
                    img.loadFromData(tag.data)
                    if not img.isNull():
                        return QPixmap.fromImage(img)
        elif ext == ".flac":
            audio = FLAC(filepath)
            for pic in audio.pictures:
                img = QImage()
                img.loadFromData(pic.data)
                if not img.isNull():
                    return QPixmap.fromImage(img)
        elif ext in (".m4a", ".aac", ".mp4"):
            audio = MP4(filepath)
            if "covr" in audio.tags:
                data = bytes(audio.tags["covr"][0])
                img = QImage()
                img.loadFromData(data)
                if not img.isNull():
                    return QPixmap.fromImage(img)
    except Exception:
        pass
    return None


C_BG        = "#0d0d14"
C_SURFACE   = "#14141f"
C_CARD      = "#1a1a2a"
C_BORDER    = "#252540"
C_ACCENT    = "#6c63ff"
C_ACCENT2   = "#ff6584"
C_TEXT      = "#e8e8f0"
C_SUBTEXT   = "#8888aa"
C_HIGHLIGHT = "#2a2a45"

STYLESHEET = f"""
QWidget {{
    background-color: {C_BG};
    color: {C_TEXT};
    font-family: 'Segoe UI', 'SF Pro Display', sans-serif;
    font-size: 13px;
}}
QLabel {{ background: transparent; border: none; }}
QPushButton#navBtn {{
    background: transparent;
    border: none;
    border-bottom: 2px solid transparent;
    color: {C_SUBTEXT};
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 1.5px;
    padding: 8px 20px;
    border-radius: 0;
}}
QPushButton#navBtn:checked {{
    color: {C_TEXT};
    border-bottom: 2px solid {C_ACCENT};
}}
QListWidget {{
    background: {C_CARD};
    border: 1px solid {C_BORDER};
    border-radius: 12px;
    padding: 6px;
    outline: none;
}}
QListWidget::item {{
    background: transparent;
    border-radius: 8px;
    padding: 5px 10px;
    color: {C_TEXT};
}}
QListWidget::item:hover {{ background: {C_HIGHLIGHT}; }}
QListWidget::item:selected {{ background: {C_ACCENT}; color: white; }}
QScrollBar:vertical {{ background: transparent; width: 6px; margin: 4px 2px; }}
QScrollBar::handle:vertical {{ background: {C_BORDER}; border-radius: 3px; min-height: 24px; }}
QScrollBar::handle:vertical:hover {{ background: {C_ACCENT}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: none; }}
QPushButton#actionBtn {{
    background: {C_CARD}; border: 1px solid {C_BORDER};
    border-radius: 10px; color: {C_TEXT};
    padding: 9px 18px; font-size: 12px; font-weight: 600;
}}
QPushButton#actionBtn:hover {{ background: {C_HIGHLIGHT}; border-color: {C_ACCENT}; }}
QPushButton#recordBtn {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #c0392b,stop:1 #e74c3c);
    border: none; border-radius: 10px; color: white;
    padding: 9px 18px; font-size: 12px; font-weight: 600;
}}
QPushButton#recordBtn:hover {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #e74c3c,stop:1 #ff6b6b);
}}
QSlider::groove:horizontal {{ height: 4px; background: {C_BORDER}; border-radius: 2px; }}
QSlider::sub-page:horizontal {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 {C_ACCENT},stop:1 {C_ACCENT2});
    border-radius: 2px;
}}
QSlider::handle:horizontal {{
    background: white; border: 2px solid {C_ACCENT};
    width: 12px; height: 12px; border-radius: 6px; margin: -4px 0;
}}
QSlider::handle:horizontal:hover {{ background: {C_ACCENT}; }}
QFrame#divider {{ background: {C_BORDER}; max-height: 1px; border: none; }}
"""

BTN_STYLE_NORMAL = "background: rgba(255,255,255,0.15); border: none; border-radius: 26px; color: white; font-size: 19px; min-width: 52px; max-width: 52px; min-height: 52px; max-height: 52px;"
BTN_STYLE_RING   = "background: rgba(255,255,255,0.22); border: 2.5px solid rgba(255,255,255,0.85); border-radius: 26px; color: white; font-size: 19px; min-width: 52px; max-width: 52px; min-height: 52px; max-height: 52px;"
BTN_STYLE_ACTIVE = "background: rgba(255,255,255,0.35); border: 2px solid white; border-radius: 26px; color: white; font-size: 19px; min-width: 52px; max-width: 52px; min-height: 52px; max-height: 52px;"
BTN_STYLE_SHUFFLE_ON = "background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #ffffff,stop:0.15 #b8b0ff,stop:1 #ff6584); border: 3px solid white; border-radius: 26px; color: white; font-size: 19px; font-weight: 900; min-width: 52px; max-width: 52px; min-height: 52px; max-height: 52px;"
BTN_STYLE_REPEAT_ON  = "background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #ffffff,stop:0.15 #b8b0ff,stop:1 #ff6584); border: 3px solid white; border-radius: 26px; color: white; font-size: 18px; font-weight: 900; min-width: 52px; max-width: 52px; min-height: 52px; max-height: 52px;"


class NowPlayingPanel(QWidget):
    """Full-bleed album art with a reveal animation + controls that fade out."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._pixmap = None
        self._playing = False
        self._art_brightness = 1.0
        self._controls_visible = True
        self.setMinimumHeight(300)
        self.setMouseTracking(True)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addStretch(1)

        # ── Controls overlay ───────────────────────────────────────────
        self._ctrl_area = QWidget()
        self._ctrl_area.setStyleSheet("background: transparent;")
        ctrl_layout = QVBoxLayout(self._ctrl_area)
        ctrl_layout.setContentsMargins(20, 12, 20, 18)
        ctrl_layout.setSpacing(8)

        self.title_label = QLabel("Select a track")
        self.title_label.setStyleSheet(
            "font-size:18px; font-weight:800; color:white;"
            " background:transparent; border:none;")
        self.title_label.setWordWrap(True)
        ctrl_layout.addWidget(self.title_label)

        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, 100)
        self.slider.setValue(0)
        self.slider.setStyleSheet("""
            QSlider::groove:horizontal { height:3px; background:rgba(255,255,255,0.25); border-radius:2px; }
            QSlider::sub-page:horizontal { background:white; border-radius:2px; }
            QSlider::handle:horizontal { background:white; border:none; width:12px; height:12px; border-radius:6px; margin:-5px 0; }
        """)
        ctrl_layout.addWidget(self.slider)

        time_row = QHBoxLayout()
        self.time_left = QLabel("0:00")
        self.time_left.setStyleSheet(
            "color:rgba(255,255,255,0.7); font-size:11px; font-family:monospace; background:transparent; border:none;")
        self.time_right = QLabel("0:00")
        self.time_right.setStyleSheet(
            "color:rgba(255,255,255,0.7); font-size:11px; font-family:monospace; background:transparent; border:none;")
        self.time_right.setAlignment(Qt.AlignRight)
        time_row.addWidget(self.time_left)
        time_row.addStretch()
        time_row.addWidget(self.time_right)
        ctrl_layout.addLayout(time_row)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        btn_row.setAlignment(Qt.AlignCenter)

        play_style = """
            QPushButton {
                background: white; border: none; border-radius: 32px;
                color: #1a1a2a; font-size: 24px; font-weight: bold;
                min-width: 64px; max-width: 64px; min-height: 64px; max-height: 64px;
                padding: 0px; margin: 0px;
            }
            QPushButton:hover { background: rgba(255,255,255,0.85); }
        """
        small_btn_style = BTN_STYLE_NORMAL + " padding: 0px; margin: 0px;"

        self.shuffle_btn    = QPushButton()
        self.prev_btn       = QPushButton("⏮")
        self.play_pause_btn = QPushButton("▶")
        self.next_btn       = QPushButton("⏭")
        self.repeat_btn     = QPushButton()

        for btn in (self.prev_btn, self.next_btn):
            btn.setStyleSheet(BTN_STYLE_NORMAL)
            btn.setCheckable(False)
        for btn in (self.shuffle_btn, self.repeat_btn):
            btn.setStyleSheet(BTN_STYLE_NORMAL)
            btn.setCheckable(False)
        self.shuffle_btn.setCheckable(True)
        self.play_pause_btn.setStyleSheet(play_style)

        self.shuffle_btn.setIcon(_icon_from_b64(_REPEAT_PNG_B64, 30))
        self.shuffle_btn.setIconSize(QSize(30, 30))
        self.repeat_btn.setIcon(_icon_from_b64(_SHUFFLE_PNG_B64, 30))
        self.repeat_btn.setIconSize(QSize(30, 30))

        btn_row.addWidget(self.shuffle_btn)
        btn_row.addWidget(self.prev_btn)
        btn_row.addWidget(self.play_pause_btn)
        btn_row.addWidget(self.next_btn)
        btn_row.addWidget(self.repeat_btn)
        ctrl_layout.addLayout(btn_row)

        root.addWidget(self._ctrl_area)

        # Enable mouse tracking on ctrl_area and all child widgets
        self._ctrl_area.setMouseTracking(True)
        for child in self._ctrl_area.findChildren(QWidget):
            child.setMouseTracking(True)
            child.installEventFilter(self)

        # ── Opacity effect ─────────────────────────────────────────────
        self._ctrl_opacity = QGraphicsOpacityEffect(self._ctrl_area)
        self._ctrl_opacity.setOpacity(1.0)
        self._ctrl_area.setGraphicsEffect(self._ctrl_opacity)

        self._ctrl_anim = QPropertyAnimation(self._ctrl_opacity, b"opacity")
        self._ctrl_anim.setEasingCurve(QEasingCurve.InOutCubic)

        # ── Brightness animation (step timer) ─────────────────────────
        self._brightness_step = 0
        self._brightness_timer = QTimer()
        self._brightness_timer.timeout.connect(self._step_brightness)

        # ── Reveal timer (1.5s delay before brightening) ───────────────
        self._reveal_timer = QTimer()
        self._reveal_timer.setSingleShot(True)
        self._reveal_timer.timeout.connect(self._begin_brighten)

        # ── Idle timer (hide controls after 3s no mouse) ───────────────
        self._idle_timer = QTimer()
        self._idle_timer.setSingleShot(True)
        self._idle_timer.timeout.connect(self._fade_controls_out)

        # Controls start fully visible (no song playing yet)
        self._ctrl_opacity.setOpacity(1.0)
        self._controls_visible = True

    # ── Mouse: show controls on move ───────────────────────────────────
    def mouseMoveEvent(self, event):
        # Only show controls when cursor is in the bottom 40% of the panel
        in_bottom = event.pos().y() >= self.height() * 0.60
        if in_bottom:
            if not self._controls_visible:
                self._fade_controls_in()
            self._idle_timer.start(5000)
        else:
            # Cursor moved to upper area — hide controls if visible and art is bright
            if self._controls_visible and self._art_brightness >= 1.0:
                self._idle_timer.stop()
                self._fade_controls_out()

    def eventFilter(self, obj, event):
        """Catch mouse moves on child widgets and treat as bottom-area hover."""
        from PyQt5.QtCore import QEvent
        if event.type() == QEvent.MouseMove:
            self._fade_controls_in()
            self._idle_timer.start(5000)
        return False  # don't consume the event

    # ── Public: call when a new track starts ───────────────────────────
    def start_reveal_sequence(self):
        self._brightness_timer.stop()
        self._reveal_timer.stop()
        self._idle_timer.stop()
        self._ctrl_anim.stop()
        # Start: art is dim, controls fully visible
        self._art_brightness = 0.0
        self._controls_visible = True
        self._ctrl_opacity.setOpacity(1.0)
        self.update()
        # After 1.5s → brighten art
        self._reveal_timer.start(1500)

    def _begin_brighten(self):
        self._brightness_step = 0
        self._brightness_timer.start(25)   # 20 steps × 25ms = 500ms

    def _step_brightness(self):
        self._brightness_step += 1
        self._art_brightness = min(1.0, self._brightness_step / 20.0)
        self.update()
        if self._art_brightness >= 1.0:
            self._brightness_timer.stop()
            self._fade_controls_out()   # art bright → fade controls

    def _fade_controls_out(self):
        self._controls_visible = False
        self._ctrl_anim.stop()
        self._ctrl_anim.setDuration(300)
        self._ctrl_anim.setEasingCurve(QEasingCurve.InCubic)
        self._ctrl_anim.setStartValue(float(self._ctrl_opacity.opacity()))
        self._ctrl_anim.setEndValue(0.0)
        self._ctrl_anim.start()

    def _fade_controls_in(self):
        # Skip if already fully visible — just reset the idle timer
        if self._controls_visible and self._ctrl_opacity.opacity() >= 0.98:
            self._idle_timer.start(5000)
            return
        self._controls_visible = True
        self._ctrl_anim.stop()
        self._ctrl_anim.setDuration(350)
        self._ctrl_anim.setEasingCurve(QEasingCurve.OutCubic)
        self._ctrl_anim.setStartValue(float(self._ctrl_opacity.opacity()))
        self._ctrl_anim.setEndValue(1.0)
        self._ctrl_anim.start()
        self._idle_timer.start(5000)

    # ── Album art API ──────────────────────────────────────────────────
    def setCover(self, pixmap):
        self._pixmap = pixmap
        self.update()

    def setPlaying(self, playing):
        self._playing = playing
        self.update()

    # ── Paint ──────────────────────────────────────────────────────────
    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        W, H = self.width(), self.height()

        if self._pixmap and not self._pixmap.isNull():
            scaled = self._pixmap.scaled(W, H, Qt.KeepAspectRatioByExpanding,
                                         Qt.SmoothTransformation)
            x = (W - scaled.width()) // 2
            y = (H - scaled.height()) // 2
            p.drawPixmap(x, y, scaled)
        else:
            grad = QLinearGradient(0, 0, W, H)
            grad.setColorAt(0, QColor("#241840"))
            grad.setColorAt(1, QColor("#0d0d14"))
            p.fillRect(0, 0, W, H, QBrush(grad))
            p.setPen(QPen(QColor(C_ACCENT)))
            p.setFont(QFont("Segoe UI", 60))
            p.drawText(self.rect(), Qt.AlignCenter, "♪")

        # Dynamic overlay: dim when brightness=0, subtle vignette when brightness=1
        b = self._art_brightness
        top_alpha = int(0   + (1.0 - b) * 140)
        mid_alpha = int(20  + (1.0 - b) * 110)
        bot_alpha = int(70  + (1.0 - b) * 60)

        overlay = QLinearGradient(0, 0, 0, H)
        overlay.setColorAt(0.0,  QColor(0, 0, 0, top_alpha))
        overlay.setColorAt(0.40, QColor(0, 0, 0, mid_alpha))
        overlay.setColorAt(1.0,  QColor(0, 0, 0, bot_alpha))
        p.fillRect(0, 0, W, H, QBrush(overlay))
        p.end()


class MusicRecorderApp(QWidget):
    def __init__(self):
        super().__init__()
        pygame.mixer.init()
        os.makedirs(DATA_FOLDER, exist_ok=True)
        self.setWindowTitle("Resonance")
        self.setFixedSize(480, 680)
        self.setStyleSheet(STYLESHEET)

        self.recording = False
        self.music_playing = False
        self.shuffle_enabled = False
        self.repeat_count = 0
        self.record_playing = False
        self.audio_data = []
        self.current_display_name = ""
        self.track_length_ms = 0
        self.playback_offset_ms = 0
        self.active_mode = None
        self.record_pending = False

        self.progress_timer = QTimer(self)
        self.progress_timer.timeout.connect(self.update_progress)
        self.record_countdown_timer = QTimer(self)
        self.record_countdown_timer.timeout.connect(self._record_countdown_tick)
        self.record_countdown_value = 0
        self.status_fade_timer = QTimer(self)
        self.status_fade_timer.setSingleShot(True)
        self.status_fade_timer.timeout.connect(self._fade_status_prefix)
        self.status_clear_timer = QTimer(self)
        self.status_clear_timer.setSingleShot(True)
        self.status_clear_timer.timeout.connect(lambda: self.status.setText(""))
        # focus zones: 'tabs' | 'controls' | 'library'
        self._focus_zone = 'library'
        self._playing_row = -1   # tracks which row is currently playing
        self._ctrl_idx = 2   # index into CTRL_BUTTONS, 2 = play/pause
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        self.status = QLabel("")
        self.status.hide()

        tabbar_wrapper = QWidget()
        tabbar_wrapper.setStyleSheet(f"background:{C_SURFACE};")
        tw_layout = QVBoxLayout(tabbar_wrapper)
        tw_layout.setContentsMargins(0, 0, 0, 0)
        tw_layout.setSpacing(0)
        tabbar = QWidget()
        tabbar.setFixedHeight(40)
        tabbar.setStyleSheet("background: transparent;")
        tl = QHBoxLayout(tabbar)
        tl.setContentsMargins(12, 0, 12, 0)
        tl.setSpacing(0)
        self.tab_music = QPushButton("MUSIC")
        self.tab_music.setObjectName("navBtn")
        self.tab_music.setCheckable(True)
        self.tab_music.setChecked(True)
        self.tab_music.clicked.connect(lambda: self._switch_tab(0))
        self.tab_rec = QPushButton("RECORDER")
        self.tab_rec.setObjectName("navBtn")
        self.tab_rec.setCheckable(True)
        self.tab_rec.clicked.connect(lambda: self._switch_tab(1))
        tl.addWidget(self.tab_music)
        tl.addWidget(self.tab_rec)
        tl.addStretch()
        tab_divider = QFrame()
        tab_divider.setFrameShape(QFrame.HLine)
        tab_divider.setFixedHeight(1)
        tab_divider.setStyleSheet(f"background: {C_BORDER}; border: none;")
        tw_layout.addWidget(tabbar)
        tw_layout.addWidget(tab_divider)
        root.addWidget(tabbar_wrapper)

        self.stack = QStackedWidget()
        self.stack.setStyleSheet("background: transparent;")
        self.stack.addWidget(self._build_music_page())
        self.stack.addWidget(self._build_recorder_page())
        root.addWidget(self.stack)
        # Ensure main window always keeps keyboard focus
        self.setFocusPolicy(Qt.StrongFocus)

    def _switch_tab(self, idx):
        self.tab_music.setChecked(idx == 0)
        self.tab_rec.setChecked(idx == 1)
        self.stack.setCurrentIndex(idx)

    def _build_music_page(self):
        page = QWidget()
        page.setStyleSheet("background: transparent;")
        outer = QVBoxLayout(page)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self.now_playing_panel = NowPlayingPanel()
        self.now_playing_panel.setFixedHeight(340)

        self.track_title_label = self.now_playing_panel.title_label
        self.music_time_left   = self.now_playing_panel.time_left
        self.music_time_right  = self.now_playing_panel.time_right
        self.music_slider      = self.now_playing_panel.slider
        self.shuffle_btn       = self.now_playing_panel.shuffle_btn
        self.prev_btn          = self.now_playing_panel.prev_btn
        self.play_pause_btn    = self.now_playing_panel.play_pause_btn
        self.next_btn          = self.now_playing_panel.next_btn
        self.repeat_btn        = self.now_playing_panel.repeat_btn
        self.album_art         = self.now_playing_panel

        self.music_slider.sliderReleased.connect(
            lambda: self.seek_position(self.music_slider.value()))
        self.enable_seek_on_progress(self.music_slider, "music")
        self.shuffle_btn.clicked.connect(self.toggle_shuffle)
        self.prev_btn.clicked.connect(self._prev_track)
        self.play_pause_btn.clicked.connect(self.toggle_music)
        self.next_btn.clicked.connect(self._next_track)
        self.repeat_btn.clicked.connect(self.toggle_repeat)

        outer.addWidget(self.now_playing_panel)

        lib_widget = QWidget()
        lib_widget.setStyleSheet(f"background: {C_BG};")
        lib_layout = QVBoxLayout(lib_widget)
        lib_layout.setContentsMargins(16, 10, 16, 10)
        lib_layout.setSpacing(6)
        pl_label = QLabel("LIBRARY")
        pl_label.setStyleSheet(
            f"font-size:9px; letter-spacing:2px; color:{C_SUBTEXT}; font-weight:700; background:transparent;")
        lib_layout.addWidget(pl_label)
        self.music_list = QListWidget()
        self.music_list.setFocusPolicy(Qt.NoFocus)  # prevent list stealing keyboard focus
        self.load_music()
        self.music_list.itemClicked.connect(self._on_music_item_clicked)
        lib_layout.addWidget(self.music_list)
        outer.addWidget(lib_widget, 1)
        return page

    def _build_recorder_page(self):
        page = QWidget()
        page.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        rec_card = QFrame()
        rec_card.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #1a0e1e,stop:1 #0d0d14);
                border: 1px solid {C_BORDER}; border-radius: 16px; min-height: 88px;
            }}
        """)
        rec_card_layout = QVBoxLayout(rec_card)
        rec_card_layout.setAlignment(Qt.AlignCenter)
        self.rec_status_label = QLabel("Ready to record")
        self.rec_status_label.setAlignment(Qt.AlignCenter)
        self.rec_status_label.setStyleSheet(
            f"font-size:14px; font-weight:700; color:{C_SUBTEXT}; background:transparent;")
        rec_card_layout.addWidget(self.rec_status_label)
        layout.addWidget(rec_card)

        self.record_slider = QSlider(Qt.Horizontal)
        self.record_slider.setRange(0, 100)
        self.record_slider.hide()
        self.record_slider.sliderReleased.connect(
            lambda: self.seek_position(self.record_slider.value()))
        self.enable_seek_on_progress(self.record_slider, "recording")

        rec_time_row = QHBoxLayout()
        self.record_time_left = QLabel("0:00")
        self.record_time_left.setStyleSheet(
            f"color:{C_SUBTEXT}; font-size:11px; font-family:monospace; background:transparent;")
        self.record_time_right = QLabel("0:00")
        self.record_time_right.setStyleSheet(
            f"color:{C_SUBTEXT}; font-size:11px; font-family:monospace; background:transparent;")
        self.record_time_right.setAlignment(Qt.AlignRight)
        rec_time_row.addWidget(self.record_time_left)
        rec_time_row.addStretch()
        rec_time_row.addWidget(self.record_time_right)

        self.record_time_widget = QWidget()
        self.record_time_widget.hide()
        rtw_l = QVBoxLayout(self.record_time_widget)
        rtw_l.setContentsMargins(0, 0, 0, 0)
        rtw_l.setSpacing(4)
        rtw_l.addWidget(self.record_slider)
        rtw_l.addLayout(rec_time_row)
        layout.addWidget(self.record_time_widget)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)
        self.record_btn = QPushButton("⏺  Record")
        self.record_btn.setObjectName("recordBtn")
        self.record_btn.clicked.connect(self.toggle_recording)
        self.cancel_record_btn = QPushButton("✕  Cancel")
        self.cancel_record_btn.setObjectName("actionBtn")
        self.cancel_record_btn.clicked.connect(self.cancel_recording)
        self.cancel_record_btn.hide()
        self.play_record_btn = QPushButton("▶  Play")
        self.play_record_btn.setObjectName("actionBtn")
        self.play_record_btn.clicked.connect(self.toggle_record_playback)
        self.play_record_btn.hide()
        self.delete_btn = QPushButton("🗑  Delete")
        self.delete_btn.setObjectName("actionBtn")
        self.delete_btn.setStyleSheet(f"""
            QPushButton {{ background:{C_CARD}; border:1px solid #5c2020; border-radius:10px; color:#e05050; padding:9px 18px; font-size:12px; font-weight:600; }}
            QPushButton:hover {{ background:#2a1414; border-color:#e05050; }}
        """)
        self.delete_btn.clicked.connect(self.delete_recording)
        self.delete_btn.hide()
        btn_row.addWidget(self.record_btn)
        btn_row.addWidget(self.cancel_record_btn)
        btn_row.addWidget(self.play_record_btn)
        btn_row.addWidget(self.delete_btn)
        layout.addLayout(btn_row)

        div = QFrame()
        div.setObjectName("divider")
        div.setFrameShape(QFrame.HLine)
        layout.addWidget(div)

        rec_pl_label = QLabel("RECORDINGS")
        rec_pl_label.setStyleSheet(
            f"font-size:9px; letter-spacing:2px; color:{C_SUBTEXT}; font-weight:700; background:transparent;")
        layout.addWidget(rec_pl_label)

        self.record_list = QListWidget()
        self.record_list.setFocusPolicy(Qt.NoFocus)
        self.record_list.itemSelectionChanged.connect(self.toggle_delete_btn)
        self.record_list.itemClicked.connect(self.play_selected_recording)
        self.load_recordings()
        layout.addWidget(self.record_list)
        return page

    def clean_name(self, filename):
        name = os.path.splitext(filename)[0]
        if "]" in name:
            name = name.split("]", 1)[1].strip()
        return name

    def load_music(self):
        self.music_list.clear()
        if not os.path.exists(MUSIC_FOLDER):
            return
        self.music_list.setIconSize(QSize(44, 44))
        for f in sorted(os.listdir(MUSIC_FOLDER), key=str.lower):
            if not f.lower().endswith((".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".opus", ".wma", ".aiff", ".aif")):
                continue
            path = os.path.join(MUSIC_FOLDER, f)
            item = QListWidgetItem(" " + self.clean_name(f))
            item.setData(Qt.UserRole, f)
            cover = extract_cover_art(path)
            if cover and not cover.isNull():
                side = min(cover.width(), cover.height())
                x = (cover.width() - side) // 2
                y = (cover.height() - side) // 2
                cover = cover.copy(x, y, side, side).scaled(
                    44, 44, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                rounded = QPixmap(44, 44)
                rounded.fill(Qt.transparent)
                painter = QPainter(rounded)
                painter.setRenderHint(QPainter.Antialiasing)
                path2 = QPainterPath()
                path2.addRoundedRect(0, 0, 44, 44, 8, 8)
                painter.setClipPath(path2)
                painter.drawPixmap(0, 0, cover)
                painter.end()
                item.setIcon(QIcon(rounded))
            else:
                placeholder = QPixmap(44, 44)
                placeholder.fill(Qt.transparent)
                painter = QPainter(placeholder)
                painter.setRenderHint(QPainter.Antialiasing)
                path2 = QPainterPath()
                path2.addRoundedRect(0, 0, 44, 44, 8, 8)
                painter.setClipPath(path2)
                grad = QLinearGradient(0, 0, 44, 44)
                grad.setColorAt(0, QColor("#241840"))
                grad.setColorAt(1, QColor("#1a1a2a"))
                painter.fillRect(0, 0, 44, 44, QBrush(grad))
                painter.setPen(QPen(QColor(C_SUBTEXT)))
                painter.setFont(QFont("Segoe UI", 16))
                painter.drawText(0, 0, 44, 44, Qt.AlignCenter, "♪")
                painter.end()
                item.setIcon(QIcon(placeholder))
            item.setSizeHint(QSize(0, 54))
            self.music_list.addItem(item)

    def _on_music_item_clicked(self, item):
        """Handle mouse click on library item — play it and reset focus."""
        self.play_selected_music()
        self.setFocus()   # take keyboard focus back from the list

    def play_selected_music(self):
        self.reset_playback()
        self.active_mode = "music"
        item = self.music_list.currentItem()
        if not item:
            return
        path = os.path.join(MUSIC_FOLDER, item.data(Qt.UserRole))
        self._load_audio(path)
        pygame.mixer.music.play()
        self.track_length_ms = self._get_length_ms(path)
        self.music_slider.setValue(0)
        self.music_time_left.setText("0:00")
        self.music_time_right.setText(self.format_time(self.track_length_ms))
        self.progress_timer.start(200)
        self.music_playing = True
        self.play_pause_btn.setText("⏸")
        self.current_display_name = self.clean_name(item.data(Qt.UserRole))
        self.track_title_label.setText(self.current_display_name)
        cover = extract_cover_art(path)
        self.album_art.setCover(cover)
        self.album_art.setPlaying(True)
        # ── Trigger the dim → brighten → fade controls sequence ──
        self.now_playing_panel.start_reveal_sequence()
        self.set_status(f"▶ {self.current_display_name}")
        # Reset keyboard focus to controls and clear list selection
        # so keyboard nav works cleanly after clicking a song
        self._playing_row = self.music_list.currentRow()
        self._focus_zone = 'controls'
        self._ctrl_idx = 2
        self._highlight_ctrl_btn(self.CTRL_BUTTONS[self._ctrl_idx])
        self.music_list.clearSelection()
        self.music_list.setCurrentRow(-1)

    def toggle_music(self):
        if self.active_mode != "music":
            self.play_selected_music()
            return
        if self.music_playing:
            pygame.mixer.music.pause()
            self.music_playing = False
            self.play_pause_btn.setText("▶")
            self.progress_timer.stop()
            self.album_art.setPlaying(False)
            self.now_playing_panel._fade_controls_in()  # show controls when paused
            self.set_status(f"⏸ {self.current_display_name}")
        else:
            pygame.mixer.music.unpause()
            self.music_playing = True
            self.play_pause_btn.setText("⏸")
            self.progress_timer.start(200)
            self.album_art.setPlaying(True)
            self.set_status(f"▶ {self.current_display_name}")

    def _prev_track(self):
        count = self.music_list.count()
        if count == 0:
            return
        row = self._playing_row if self._playing_row >= 0 else 0
        self.music_list.setCurrentRow((row - 1) % count)
        self.play_selected_music()

    def _next_track(self):
        count = self.music_list.count()
        if count == 0:
            return
        if self.shuffle_enabled:
            import random
            self.music_list.setCurrentRow(random.randrange(count))
        else:
            row = self._playing_row if self._playing_row >= 0 else -1
            self.music_list.setCurrentRow((row + 1) % count)
        self.play_selected_music()

    def toggle_shuffle(self):
        self.shuffle_enabled = self.shuffle_btn.isChecked()
        if self.shuffle_enabled:
            self._shuffle_was_on = True
            self.shuffle_btn.setStyleSheet(BTN_STYLE_SHUFFLE_ON)
        else:
            # Show ring only if it was previously turned on
            self.shuffle_btn.setStyleSheet(BTN_STYLE_RING if self._shuffle_was_on else BTN_STYLE_NORMAL)
        self.shuffle_btn.setIcon(_icon_from_b64(_REPEAT_PNG_B64, 30))
        self.shuffle_btn.setIconSize(QSize(30, 30))

    def toggle_repeat(self):
        self.repeat_count = (self.repeat_count + 1) % 3
        if self.repeat_count > 0:
            self._repeat_was_on = True
        self._update_repeat_btn()

    def _update_repeat_btn(self):
        """Refresh repeat button style and icon based on current repeat_count."""
        if self.repeat_count == 0:
            # Show ring only if repeat was previously used
            self.repeat_btn.setStyleSheet(BTN_STYLE_RING if self._repeat_was_on else BTN_STYLE_NORMAL)
            self.repeat_btn.setIcon(_icon_from_b64(_SHUFFLE_PNG_B64, 30))
            self.repeat_btn.setIconSize(QSize(30, 30))
            self.repeat_btn.setText("")
        elif self.repeat_count == 1:
            # Repeat once — gradient glow + white SVG icon + "1" overlay not possible,
            # so use gradient bg with white SVG icon and overlay text via stylesheet
            self.repeat_btn.setStyleSheet(BTN_STYLE_REPEAT_ON)
            self.repeat_btn.setIcon(QIcon())
            self.repeat_btn.setIconSize(QSize(0, 0))
            self.repeat_btn.setText("↻1")
        elif self.repeat_count == 2:
            self.repeat_btn.setStyleSheet(BTN_STYLE_REPEAT_ON)
            self.repeat_btn.setIcon(QIcon())
            self.repeat_btn.setIconSize(QSize(0, 0))
            self.repeat_btn.setText("↻2")

    def enable_seek_on_progress(self, bar, mode):
        def mousePressEvent(event):
            if self.track_length_ms == 0:
                return
            ratio = max(0.0, min(1.0, event.pos().x() / bar.width()))
            self.seek_position(int(ratio * 100))
        bar.mousePressEvent = mousePressEvent

    def toggle_recording(self):
        pygame.mixer.music.stop()
        self.record_playing = False
        self.play_record_btn.setText("▶  Play")
        if not self.recording and not self.record_pending:
            self.record_pending = True
            self.record_btn.hide()
            self.cancel_record_btn.show()
            self.record_countdown_value = 3
            self.rec_status_label.setStyleSheet(
                f"font-size:14px; font-weight:700; color:{C_ACCENT2}; background:transparent;")
            self.rec_status_label.setText(f"Recording in {self.record_countdown_value}…")
            self.set_status(f"🎙 {self.record_countdown_value}…")
            self.record_countdown_timer.start(1000)
        elif self.recording:
            self.stop_recording()

    def cancel_recording(self):
        if not self.record_pending:
            return
        self.record_pending = False
        self.record_countdown_timer.stop()
        self.cancel_record_btn.hide()
        self.record_btn.show()
        self.record_btn.setText("⏺  Record")
        self.rec_status_label.setStyleSheet(
            f"font-size:14px; font-weight:700; color:{C_SUBTEXT}; background:transparent;")
        self.rec_status_label.setText("Ready to record")
        self.set_status("✖ Cancelled")

    def _record_countdown_tick(self):
        if not self.record_pending:
            self.record_countdown_timer.stop()
            return
        self.record_countdown_value -= 1
        if self.record_countdown_value > 0:
            self.rec_status_label.setText(f"Recording in {self.record_countdown_value}…")
            self.set_status(f"🎙 {self.record_countdown_value}…")
        else:
            self.record_countdown_timer.stop()
            self.start_recording()

    def start_recording(self):
        if not self.record_pending:
            return
        self.record_pending = False
        self.cancel_record_btn.hide()
        self.record_btn.show()
        self.audio_data = []
        self.recording = True
        self.record_btn.setText("⏹  Stop")
        self.rec_status_label.setStyleSheet(
            "font-size:14px; font-weight:700; color:#e05050; background:transparent;")
        self.rec_status_label.setText("● Recording…")
        self.set_status("● REC")
        self.stream = sd.InputStream(
            samplerate=SAMPLE_RATE, channels=1, dtype='float32', callback=self.audio_callback)
        self.stream.start()

    def audio_callback(self, indata, frames, time_info, status):
        if self.recording:
            self.audio_data.append(indata.copy())

    def stop_recording(self):
        self.recording = False
        self.record_btn.setText("⏺  Record")
        self.stream.stop()
        self.stream.close()
        audio = np.concatenate(self.audio_data, axis=0)
        max_val = np.max(np.abs(audio))
        if max_val > 0:
            audio = audio / max_val
        audio = np.int16(audio * 32767)
        filename = time.strftime("rec_%d-%m-%y_%H-%M.wav", time.localtime())
        write(os.path.join(RECORDINGS_FOLDER, filename), SAMPLE_RATE, audio)
        self.load_recordings()
        self.record_time_widget.hide()
        self.play_record_btn.hide()
        self.delete_btn.hide()
        self.rec_status_label.setStyleSheet(
            f"font-size:14px; font-weight:700; color:{C_ACCENT}; background:transparent;")
        self.rec_status_label.setText(f"Saved: {self.clean_name(filename)}")
        self.set_status("✓ Saved")

    def load_recordings(self):
        self.record_list.clear()
        files = [f for f in os.listdir(RECORDINGS_FOLDER) if f.endswith(".wav")]
        files.sort(key=lambda f: os.path.getmtime(
            os.path.join(RECORDINGS_FOLDER, f)), reverse=True)
        for f in files:
            item = QListWidgetItem("  🎙  " + self.clean_name(f))
            item.setData(Qt.UserRole, f)
            item.setSizeHint(QSize(0, 42))
            self.record_list.addItem(item)
        self.delete_btn.hide()
        self.play_record_btn.hide()
        self.record_btn.show()

    def toggle_delete_btn(self):
        if self.record_list.currentItem():
            self.record_btn.hide()
            self.delete_btn.show()
            self.play_record_btn.show()
        else:
            self.delete_btn.hide()
            self.play_record_btn.hide()
            self.record_btn.show()

    def delete_recording(self):
        pygame.mixer.music.stop()
        self.record_playing = False
        self.play_record_btn.setText("▶  Play")
        item = self.record_list.currentItem()
        if not item:
            return
        os.remove(os.path.join(RECORDINGS_FOLDER, item.data(Qt.UserRole)))
        self.load_recordings()
        self.set_status("🗑 Deleted")
        self.progress_timer.stop()
        self.music_slider.setValue(0)
        self.record_slider.setValue(0)
        self.music_time_left.setText("0:00")
        self.music_time_right.setText("0:00")
        self.record_time_left.setText("0:00")
        self.record_time_right.setText("0:00")
        self.record_time_widget.hide()
        self.rec_status_label.setStyleSheet(
            f"font-size:14px; font-weight:700; color:{C_SUBTEXT}; background:transparent;")
        self.rec_status_label.setText("Ready to record")

    def play_selected_recording(self):
        self.reset_playback()
        self.active_mode = "recording"
        item = self.record_list.currentItem()
        if not item:
            return
        path = os.path.join(RECORDINGS_FOLDER, item.data(Qt.UserRole))
        pygame.mixer.music.load(path)
        pygame.mixer.music.play()
        self.track_length_ms = int(pygame.mixer.Sound(path).get_length() * 1000)
        self.record_slider.setValue(0)
        self.record_time_widget.show()
        self.record_slider.show()
        self.record_time_left.setText("0:00")
        self.record_time_right.setText(self.format_time(self.track_length_ms))
        self.progress_timer.start(200)
        self.record_playing = True
        self.play_record_btn.setText("⏸  Pause")
        self.play_record_btn.show()
        self.delete_btn.show()
        self.record_btn.hide()
        self.current_display_name = self.clean_name(item.data(Qt.UserRole))
        self.rec_status_label.setStyleSheet(
            f"font-size:14px; font-weight:700; color:{C_TEXT}; background:transparent;")
        self.rec_status_label.setText(f"▶  {self.current_display_name}")
        self.set_status(f"▶ {self.current_display_name}")

    def toggle_record_playback(self):
        if self.active_mode != "recording":
            self.play_selected_recording()
            return
        if self.record_playing:
            pygame.mixer.music.pause()
            self.record_playing = False
            self.play_record_btn.setText("▶  Play")
            self.progress_timer.stop()
            self.record_btn.show()
            self.set_status(f"⏸ {self.current_display_name}")
        else:
            pygame.mixer.music.unpause()
            self.record_playing = True
            self.play_record_btn.setText("⏸  Pause")
            self.progress_timer.start(200)
            self.record_btn.hide()
            self.set_status(f"▶ {self.current_display_name}")

    def format_time(self, ms):
        ms = max(0, int(ms))
        s = ms // 1000
        return f"{s // 60}:{s % 60:02d}"

    def set_status(self, text):
        self.status.setText(text)
        if text.startswith(("▶", "⏸")):
            self.status_fade_timer.start(2000)
        elif text.startswith(("✓", "✖", "🗑", "●")):
            self.status_clear_timer.start(2500)

    def _fade_status_prefix(self):
        text = self.status.text()
        if text.startswith(("▶", "⏸")):
            parts = text.split(" ", 1)
            if len(parts) == 2:
                self.status.setText(parts[1])

    def update_progress(self):
        if self.track_length_ms == 0:
            return
        pos = pygame.mixer.music.get_pos()
        if pos < 0:
            absolute_pos, percent = self.track_length_ms, 100
        else:
            absolute_pos = self.playback_offset_ms + pos
            percent = min(int((absolute_pos / self.track_length_ms) * 100), 100)

        if self.active_mode == "music":
            self.music_slider.setValue(percent)
            self.music_time_left.setText(self.format_time(absolute_pos))
            self.music_time_right.setText(self.format_time(self.track_length_ms))
        elif self.active_mode == "recording":
            self.record_slider.setValue(percent)
            self.record_time_left.setText(self.format_time(absolute_pos))
            self.record_time_right.setText(self.format_time(self.track_length_ms))

        if percent >= 100:
            self.progress_timer.stop()
            self.playback_offset_ms = 0
            if self.active_mode == "music":
                if self.repeat_count > 0:
                    self.repeat_count -= 1
                    if self.repeat_count == 0:
                        self._update_repeat_btn()
                    self.music_list.setCurrentRow(self._playing_row)
                    self.play_selected_music()
                    return
                if self.shuffle_enabled:
                    import random
                    count = self.music_list.count()
                    if count > 1:
                        self.music_list.setCurrentRow(random.randrange(count))
                        self.play_selected_music()
                        return
                # Auto-advance to next track
                count = self.music_list.count()
                if count > 1 and self._playing_row >= 0:
                    next_row = (self._playing_row + 1) % count
                    self.music_list.setCurrentRow(next_row)
                    self.play_selected_music()
                    return
                self.music_playing = False
                self.play_pause_btn.setText("▶")
                self.album_art.setPlaying(False)
                self.now_playing_panel._fade_controls_in()
            elif self.active_mode == "recording":
                self.record_playing = False
                self.play_record_btn.setText("▶  Play")
                self.record_btn.show()

    def seek_position(self, value):
        if self.track_length_ms == 0:
            return
        was_playing = self.music_playing if self.active_mode == "music" else self.record_playing
        self.progress_timer.stop()
        self.playback_offset_ms = int((value / 100) * self.track_length_ms)
        pygame.mixer.music.play(start=self.playback_offset_ms / 1000)
        if not was_playing:
            pygame.mixer.music.pause()
            self.update_progress()
        else:
            self.progress_timer.start(200)

    # ─── Multi-format audio helpers ───────────────────────────────────────────
    def _load_audio(self, filepath):
        """Load any audio format into pygame, converting via pydub if needed."""
        ext = os.path.splitext(filepath)[1].lower()
        native = (".mp3", ".wav", ".ogg", ".opus")

        # Clean up previous temp file
        tmp = getattr(self, '_audio_tmp_file', None)
        if tmp and os.path.exists(tmp):
            try:
                os.remove(tmp)
            except Exception:
                pass
        self._audio_tmp_file = None

        if ext in native:
            pygame.mixer.music.load(filepath)
            return

        # Try pydub for non-native formats (flac, m4a, aac, wma, aiff, etc.)
        try:
            from pydub import AudioSegment
            import tempfile
            audio = AudioSegment.from_file(filepath)
            tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
            tmp.close()
            audio.export(tmp.name, format="wav")
            self._audio_tmp_file = tmp.name
            pygame.mixer.music.load(tmp.name)
            return
        except Exception:
            pass

        # Last resort: try loading directly
        try:
            pygame.mixer.music.load(filepath)
        except Exception as e:
            print(f"Cannot load {filepath}: {e}")

    def _get_length_ms(self, filepath):
        """Get track duration in ms supporting all audio formats."""
        # Try mutagen first — supports all formats accurately
        try:
            import mutagen
            audio = mutagen.File(filepath)
            if audio is not None and audio.info.length:
                return int(audio.info.length * 1000)
        except Exception:
            pass
        # Fallback: use pygame on the loaded file
        try:
            tmp = getattr(self, '_audio_tmp_file', None)
            src = tmp if tmp and os.path.exists(tmp) else filepath
            return int(pygame.mixer.Sound(src).get_length() * 1000)
        except Exception:
            return 0

    def reset_playback(self):
        pygame.mixer.music.stop()
        self.progress_timer.stop()
        self.playback_offset_ms = 0
        self.track_length_ms = 0
        self.music_playing = False
        self.record_playing = False
        self.recording = False
        self.record_pending = False
        self.music_slider.setValue(0)
        self.record_slider.setValue(0)
        self.music_time_left.setText("0:00")
        self.music_time_right.setText("0:00")
        self.record_time_left.setText("0:00")
        self.record_time_right.setText("0:00")
        self.record_time_widget.hide()
        self.play_record_btn.hide()
        self.delete_btn.hide()
        self.cancel_record_btn.hide()
        self.record_btn.show()
        self.play_pause_btn.setText("▶")
        self.album_art.setCover(None)
        self.album_art.setPlaying(False)


    # ─── Keyboard Controls ────────────────────────────────────────────────────
    # Zones:    'tabs' → 'controls' → 'library'  (up/down to move between)
    # Controls: buttons = ['shuffle','prev','play','next','repeat']  (left/right to move)

    CTRL_BUTTONS = ['shuffle', 'prev', 'play', 'next', 'repeat']

    def _btn_widget(self, name):
        return {
            'shuffle': self.shuffle_btn,
            'prev':    self.prev_btn,
            'play':    self.play_pause_btn,
            'next':    self.next_btn,
            'repeat':  self.repeat_btn,
        }[name]

    def _highlight_ctrl_btn(self, name):
        """Make focused button fully white circle with black icon; others dim."""
        for b in self.CTRL_BUTTONS:
            w = self._btn_widget(b)
            if b == name:
                # Active: white circle — use correct size per button type
                if b == 'play':
                    w.setStyleSheet("""
                        QPushButton {
                            background: white;
                            border: none;
                            border-radius: 32px;
                            color: #1a1a2a;
                            font-size: 24px;
                            font-weight: bold;
                            min-width: 64px; max-width: 64px;
                            min-height: 64px; max-height: 64px;
                            padding: 0px; margin: 0px;
                        }
                    """)
                else:
                    w.setStyleSheet("""
                        QPushButton {
                            background: white;
                            border: none;
                            border-radius: 26px;
                            color: #1a1a2a;
                            font-size: 19px;
                            font-weight: bold;
                            min-width: 52px; max-width: 52px;
                            min-height: 52px; max-height: 52px;
                        }
                    """)
                # For shuffle/repeat focused: render dark icon on white circle
                if b == 'shuffle':
                    w.setIcon(_make_dark_icon(_REPEAT_PNG_B64, 26))
                    w.setIconSize(QSize(26, 26))
                    w.setText("")
                elif b == 'repeat':
                    w.setIcon(_make_dark_icon(_SHUFFLE_PNG_B64, 26))
                    w.setIconSize(QSize(26, 26))
                    w.setText("")
            else:
                # Inactive: semi-transparent dark circle
                if b == 'play':
                    w.setStyleSheet("""
                        QPushButton {
                            background: rgba(0,0,0,0.45);
                            border: none;
                            border-radius: 32px;
                            color: white;
                            font-size: 24px;
                            font-weight: bold;
                            min-width: 64px; max-width: 64px;
                            min-height: 64px; max-height: 64px;
                            padding: 0px; margin: 0px;
                        }
                    """)
                else:
                    # Keep shuffle/repeat glow if they are active
                    if b == 'shuffle' and self.shuffle_enabled:
                        w.setStyleSheet(BTN_STYLE_SHUFFLE_ON)
                        w.setIcon(_icon_from_b64(_REPEAT_PNG_B64, 30))
                    elif b == 'repeat' and self.repeat_count > 0:
                        w.setStyleSheet(BTN_STYLE_REPEAT_ON)
                        w.setIcon(QIcon())
                        w.setText("↻1" if self.repeat_count == 1 else "↻2")
                    else:
                        w.setStyleSheet("""
                            QPushButton {
                                background: rgba(0,0,0,0.35);
                                border: none;
                                border-radius: 26px;
                                color: white;
                                font-size: 19px;
                                min-width: 52px; max-width: 52px;
                                min-height: 52px; max-height: 52px;
                            }
                        """)
                        if b in ('shuffle', 'repeat'):
                            b64 = _REPEAT_PNG_B64 if b == 'shuffle' else _SHUFFLE_PNG_B64
                            w.setIcon(_icon_from_b64(b64, 26))
                            w.setText("")

    def _clear_ctrl_highlight(self):
        """Restore all buttons to their normal/active glass style."""
        play_style = """
            QPushButton {
                background: white; border: none; border-radius: 32px;
                color: #1a1a2a; font-size: 24px; font-weight: bold;
                min-width: 64px; max-width: 64px; min-height: 64px; max-height: 64px;
                padding: 0px; margin: 0px;
            }
            QPushButton:hover { background: rgba(255,255,255,0.85); }
        """
        self.play_pause_btn.setStyleSheet(play_style)
        for b in ('prev', 'next', 'repeat'):
            self._btn_widget(b).setStyleSheet(BTN_STYLE_NORMAL)
        # Shuffle keeps its glow if enabled
        self.shuffle_btn.setStyleSheet(BTN_STYLE_SHUFFLE_ON if self.shuffle_enabled else (BTN_STYLE_RING if self._shuffle_was_on else BTN_STYLE_NORMAL))
        # Restore shuffle to correct state
        if self.shuffle_enabled:
            self.shuffle_btn.setStyleSheet(BTN_STYLE_SHUFFLE_ON)
        self.shuffle_btn.setIcon(_icon_from_b64(_REPEAT_PNG_B64, 30))
        self.shuffle_btn.setIconSize(QSize(30, 30))
        self.shuffle_btn.setText("")
        # Restore repeat button to correct state
        self._update_repeat_btn()

    def _set_focus_zone(self, zone):
        prev_zone = getattr(self, '_focus_zone', 'library')
        self._focus_zone = zone

        if zone == 'controls':
            self._ctrl_idx = 2            # start on play/pause (index 2)
            self.now_playing_panel._fade_controls_in()
            self.music_list.clearSelection()
            self.music_list.setCurrentRow(-1)
            self._highlight_ctrl_btn(self.CTRL_BUTTONS[self._ctrl_idx])

        elif zone == 'library':
            self._clear_ctrl_highlight()
            self.now_playing_panel._fade_controls_out()
            # Always reset selection when entering library from keyboard
            # so ↑/↓ navigation always starts fresh
            self.music_list.clearSelection()
            self.music_list.setCurrentRow(-1)

        elif zone == 'tabs':
            self._clear_ctrl_highlight()
            self.music_list.clearSelection()
            self.music_list.setCurrentRow(-1)
            self.now_playing_panel._fade_controls_out()

    def keyPressEvent(self, event):
        key = event.key()
        count = self.music_list.count()

        # ── TAB BAR zone ──────────────────────────────────────────────
        if self._focus_zone == 'tabs':
            if key == Qt.Key_Left:
                self._switch_tab(0)
            elif key == Qt.Key_Right:
                self._switch_tab(1)
            elif key == Qt.Key_Down:
                if self.stack.currentIndex() == 0:
                    self._set_focus_zone('controls')
            # Only ↓ enters controls — nothing else does
            return

        # Music page only below
        if self.stack.currentIndex() != 0:
            return

        # ── CONTROLS zone ─────────────────────────────────────────────
        if self._focus_zone == 'controls':
            idx = getattr(self, '_ctrl_idx', 2)
            # Every key press keeps controls fully bright + resets the 5s timer
            self.now_playing_panel._ctrl_anim.stop()
            self.now_playing_panel._ctrl_opacity.setOpacity(1.0)
            self.now_playing_panel._controls_visible = True
            self.now_playing_panel._idle_timer.start(5000)

            if key == Qt.Key_Left:
                if idx > 0:                # not at leftmost button
                    self._ctrl_idx = idx - 1
                    self._highlight_ctrl_btn(self.CTRL_BUTTONS[self._ctrl_idx])
                # else: already at leftmost, do nothing

            elif key == Qt.Key_Right:
                if idx < len(self.CTRL_BUTTONS) - 1:   # not at rightmost
                    self._ctrl_idx = idx + 1
                    self._highlight_ctrl_btn(self.CTRL_BUTTONS[self._ctrl_idx])
                # else: already at rightmost, do nothing

            elif key in (Qt.Key_Return, Qt.Key_Enter):
                btn = self.CTRL_BUTTONS[idx]
                if btn == 'play':
                    self.toggle_music()
                elif btn == 'prev':
                    self._prev_track()
                    # After changing track, reset focus back to play button
                    self._ctrl_idx = 2
                    self._highlight_ctrl_btn(self.CTRL_BUTTONS[self._ctrl_idx])
                elif btn == 'next':
                    self._next_track()
                    # After changing track, reset focus back to play button
                    self._ctrl_idx = 2
                    self._highlight_ctrl_btn(self.CTRL_BUTTONS[self._ctrl_idx])
                elif btn == 'shuffle':
                    self.shuffle_btn.setChecked(not self.shuffle_btn.isChecked())
                    self.toggle_shuffle()
                elif btn == 'repeat':
                    self.toggle_repeat()

            elif key == Qt.Key_Down:
                self._set_focus_zone('library')

            elif key == Qt.Key_Up:
                self._set_focus_zone('tabs')

            # Space and other keys do nothing in controls
            return

        # ── LIBRARY zone ───────────────────────────────────────────────
        if self._focus_zone == 'library':
            current_row = self.music_list.currentRow()

            if key == Qt.Key_Down:
                if count > 0:
                    if current_row < 0:
                        new_row = 0   # nothing selected — start at first item
                    else:
                        new_row = min(count - 1, current_row + 1)
                    self.music_list.setCurrentRow(new_row)
                    self.music_list.scrollToItem(self.music_list.currentItem())

            elif key == Qt.Key_Up:
                if current_row <= 0:
                    # At top (row 0) or nothing selected (row -1) → go to controls
                    self.music_list.clearSelection()
                    self.music_list.setCurrentRow(-1)
                    self._set_focus_zone('controls')
                else:
                    self.music_list.setCurrentRow(current_row - 1)
                    self.music_list.scrollToItem(self.music_list.currentItem())

            elif key in (Qt.Key_Return, Qt.Key_Enter):
                self.play_selected_music()

            # All other keys (including left/right, space) do nothing in library
            return


QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
app = QApplication(sys.argv)
window = MusicRecorderApp()
window.show()
window.setFocus()
sys.exit(app.exec_())