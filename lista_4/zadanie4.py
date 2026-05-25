from OpenGL.GL import *
from OpenGL.GLUT import *
import numpy as np
import math as mt
import ctypes
import sys

vsc = """
attribute vec3 pozycja;
attribute vec4 kolor;
varying vec4 frag_kolor;
uniform mat4 transform; 

void main() {
    gl_Position = transform * vec4(pozycja, 1.0);
    frag_kolor = kolor;
} """

fsc = """
varying vec4 frag_kolor;
void main() {
    gl_FragColor = frag_kolor;
} """

prog = None
scena = [] 

def doShaders():
    global prog
    prog = glCreateProgram()
    vshader = glCreateShader(GL_VERTEX_SHADER)
    glShaderSource(vshader, vsc)
    glCompileShader(vshader)
    fshader = glCreateShader(GL_FRAGMENT_SHADER)
    glShaderSource(fshader, fsc)
    glCompileShader(fshader)
    glAttachShader(prog, vshader)
    glAttachShader(prog, fshader)
    glLinkProgram(prog)
    glUseProgram(prog)

def setupVAO(positions, indices, color):
    global prog
    data = np.zeros(len(positions), [("poz", np.float32, 3), ("kol", np.float32, 4)])
    data["poz"] = positions
    data["kol"] = [color] * len(positions)

    current_vao = glGenVertexArrays(1)
    glBindVertexArray(current_vao)

    vbo = glGenBuffers(1)
    glBindBuffer(GL_ARRAY_BUFFER, vbo)
    glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_STATIC_DRAW)

    stride = data.strides[0]
    pos_loc = glGetAttribLocation(prog, "pozycja")
    glEnableVertexAttribArray(pos_loc)
    glVertexAttribPointer(pos_loc, 3, GL_FLOAT, False, stride, ctypes.c_void_p(0))

    col_loc = glGetAttribLocation(prog, "kolor")
    glEnableVertexAttribArray(col_loc)
    offset_kol = ctypes.c_void_p(data.dtype["poz"].itemsize)
    glVertexAttribPointer(col_loc, 4, GL_FLOAT, False, stride, offset_kol)

    inds = np.array(indices, dtype=np.uint32)
    ebo = glGenBuffers(1)
    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ebo)
    glBufferData(GL_ELEMENT_ARRAY_BUFFER, inds.nbytes, inds, GL_STATIC_DRAW)

    glBindVertexArray(0)
    return current_vao, len(indices)

def getPrismGeometry(a, b, c):
    x, y, z = a/2, b/2, c/2
    v = [[-x,-y,-z], [x,-y,-z], [x,y,-z], [-x,y,-z], [-x,-y, z], [x,-y, z], [x,y, z], [-x,y, z]]
    idx = [0,1,2, 0,2,3, 4,5,6, 4,6,7, 0,4,7, 0,7,3, 1,5,6, 1,6,2, 3,2,6, 3,6,7, 0,1,5, 0,5,4]
    return v, idx

def getPyramidGeometry(d, h):
    R = d / mt.sqrt(3)
    v = [[0, h/2, 0], [R * mt.cos(mt.pi/2), -h/2, R * mt.sin(mt.pi/2)], [R * mt.cos(7*mt.pi/6), -h/2, R * mt.sin(7*mt.pi/6)], [R * mt.cos(11*mt.pi/6), -h/2, R * mt.sin(11*mt.pi/6)]]
    idx = [0,1,2, 0,2,3, 0,3,1, 1,2,3]
    return v, idx

def getCylinderGeometry(r, h, N=32):
    v, idx = [], []
    for i in range(N):
        ang = 2.0 * mt.pi * i / N
        x, z = r * mt.cos(ang), r * mt.sin(ang)
        v.append([x, -h/2, z]) 
        v.append([x, h/2, z])  
        v1 = 2 * i
        v2 = 2 * i + 1
        v3 = 2 * ((i + 1) % N)
        v4 = 2 * ((i + 1) % N) + 1
        idx.extend([v1, v2, v3, v2, v4, v3])
    idx_srodek_dol = 2 * N
    idx_srodek_gora = 2 * N + 1
    v.append([0.0, -h/2, 0.0]) 
    v.append([0.0, h/2, 0.0])  
    for i in range(N):
        v1 = 2 * i                 
        v2 = 2 * i + 1             
        v3 = 2 * ((i + 1) % N)     
        v4 = 2 * ((i + 1) % N) + 1 
        idx.extend([idx_srodek_dol, v3, v1])
        idx.extend([idx_srodek_gora, v2, v4])
    return v, idx

def getConeGeometry(r, h, N=32):
    v = [[0, h/2, 0]]
    idx = []
    for i in range(N):
        ang = 2.0 * mt.pi * i / N
        v.append([r * mt.cos(ang), -h/2, r * mt.sin(ang)])
        idx.extend([0, i+1, (i+1)%N + 1])
    return v, idx

def addBlock():
    print("\nSYSTEM DODAWANIA BRYŁ")
    print("1-Prostopadłościan, 2-Ostrosłup, 3-Cylinder, 4-Stożek")
    typ = input("Wybierz typ bryły: ")
    
    if typ == '1':
        a, b, c = map(float, input("Podaj wymiary prostopadłościanu (a b c): ").split())
        v, idx = getPrismGeometry(a, b, c)
    elif typ == '2':
        d, h = map(float, input("Podaj parametry ostrosłupa (d h): ").split())
        v, idx = getPyramidGeometry(d, h)
    elif typ == '3':
        r, h = map(float, input("Podaj parametry cylindra (r h): ").split())
        v, idx = getCylinderGeometry(r, h)
    else:
        r, h = map(float, input("Podaj parametry stożka (r h): ").split())
        v, idx = getConeGeometry(r, h)

    print("\n Kolor ")
    r_c, g_c, b_c = map(float, input("Podaj kolor RGB (np. 1.0 0.5 0.0): ").split())
    kolor = (r_c, g_c, b_c, 1.0)

    print("\n Pozycja ")
    pos_x, pos_y, pos_z = map(float, input("Podaj pozycję X Y Z (np. -0.5 0.2 -3.0): ").split())
    pozycja = [pos_x, pos_y, pos_z]

    print("\n Obrót ")
    os_obrotu = input("Wybierz oś obrotu (X, Y lub Z): ").upper()
    kat_stopnie = float(input("Podaj kąt obrotu w stopniach (np. 45): "))
    kat_radiany = mt.radians(kat_stopnie)

    vao_id, count = setupVAO(v, idx, kolor)

    nowy_obiekt = {
        "vao": vao_id,
        "count": count,
        "pozycja": pozycja,
        "os": os_obrotu,
        "kat": kat_radiany
    }
    scena.append(nowy_obiekt)
    print(f"\nSukces! Dodano obiekt. Łączna liczba brył na scenie: {len(scena)}")

def deleteBlock():
    if len(scena) > 0:
        stary_obiekt = scena.pop()
        glDeleteVertexArrays(1, [stary_obiekt["vao"]])
        print(f"\nUsunięto ostatnią bryłę. Pozostało: {len(scena)}")
    else:
        print("\nScena jest już pusta!")


theta = 0.0          
is_rotating = False  

def keyboard(k, x, y):
    global is_rotating
    key = k.decode("utf-8")
    
    if key in ['1', '2', '3', '4']:
        chooseShape(key)
        glutPostRedisplay()
    elif key == '+' or key == '=':
        addBlock()
        glutPostRedisplay()
    elif key == '-':
        deleteBlock()
        glutPostRedisplay()
    elif key == ' ':
        is_rotating = not is_rotating
        print(f"Automatyczny obrót: {'URUCHOMIONY' if is_rotating else 'WSTRZYMANY'}")
    elif key == 'q' or key == 'Q':
        glutLeaveMainLoop()
        sys.exit(0)
         
def show():
    global theta, is_rotating
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glUseProgram(prog)

    if is_rotating:
        theta += 0.02  

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glFrustum(-1.0, 1.0, -1.0, 1.0, 1.0, 10.0) 
    proj_matrix = glGetFloatv(GL_PROJECTION_MATRIX)

    for obj in scena:
        aktualny_kat = obj["kat"] + theta
        
        c = mt.cos(aktualny_kat)
        s = mt.sin(aktualny_kat)

        if obj["os"] == 'X':
            rot = np.array([[1,0,0,0], [0,c,-s,0], [0,s,c,0], [0,0,0,1]], dtype=np.float32)
        elif obj["os"] == 'Y':
            rot = np.array([[c,0,s,0], [0,1,0,0], [-s,0,c,0], [0,0,0,1]], dtype=np.float32)
        else: 
            rot = np.array([[c,-s,0,0], [s,c,0,0], [0,0,1,0], [0,0,0,1]], dtype=np.float32)

        trans = np.eye(4, dtype=np.float32)
        trans[0, 3] = obj["pozycja"][0]
        trans[1, 3] = obj["pozycja"][1]
        trans[2, 3] = obj["pozycja"][2]

        model_matrix = np.matmul(trans, rot)
        
        mvp_matrix = np.matmul(proj_matrix, model_matrix)

        transform_loc = glGetUniformLocation(prog, "transform")
        glUniformMatrix4fv(transform_loc, 1, GL_TRUE, mvp_matrix)

        glBindVertexArray(obj["vao"])
        glDrawElements(GL_TRIANGLES, obj["count"], GL_UNSIGNED_INT, None)

    glutSwapBuffers()
    
    glutPostRedisplay()

glutInit()
glutInitDisplayMode(GLUT_RGBA | GLUT_DEPTH | GLUT_DOUBLE)
glutInitWindowSize(800, 800)
glutCreateWindow(b"Zadanie 4 - Scena Wielu Bryl")
glEnable(GL_DEPTH_TEST)

doShaders()

print("SCENA INICJALIZACYJNA")
print("Okno graficzne sterowanie:")
print("Klawisz [+] - Dodaj nową bryłę | Klawisz [-] - Usuń bryłę | [q] - Wyjście")
print("Dodaj pierwszą bryłę, aby rozpocząć:")
addBlock()

glutDisplayFunc(show)
glutIdleFunc(show)
glutKeyboardFunc(keyboard)
glutMainLoop()
