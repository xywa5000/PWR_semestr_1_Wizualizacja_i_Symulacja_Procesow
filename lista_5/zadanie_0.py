import glfw

if not glfw.init():
    raise RuntimeError("GLFW init failed")

window = glfw.create_window(800, 600, "WSL Test", None, None)

if not window:
    glfw.terminate()
    raise RuntimeError("Window creation failed")

while not glfw.window_should_close(window):
    glfw.poll_events()

glfw.terminate()