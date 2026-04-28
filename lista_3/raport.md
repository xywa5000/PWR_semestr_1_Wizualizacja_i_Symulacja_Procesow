# Wizualizacja i Symulacja Procesów

## Lista 3.

### Zadanie 1.

Człon inercyjny pierwszego rzędu opisany jest równaniem różniczkowym zwyczajnym (ODE):
$$T \frac{dy(t)}{dt} + y(t) = k \cdot u(t)$$
gdzie:
* $T$ – stała czasowa [s],
* $k$ – wzmocnienie układu,
* $u(t)$ – sygnał wejściowy (pobudzenie),
* $y(t)$ – odpowiedź układu (sygnał wyjściowy).



#### Metoda Eulera
Postać jawna względem pochodnej:
$$\frac{dy}{dt} = \frac{1}{T} (ku(t) - y(t))$$

Przybliżenie pochodnej ilorazem różnicowym w przód z krokiem $h$:
$$\frac{y_{n+1} - y_n}{h} = \frac{1}{T} (ku_n - y_n)$$

Ostateczny wzór rekurencyjny wykorzystany w kodzie to:
$$y_{n+1} = y_n + h \cdot \left[ \frac{1}{T} (k u_n - y_n) \right]$$

#### Skok jednostkowy
Dla skoku jednostkowego przyjmujemy $u(t) = 1$ dla $t \ge 0$, czyli: 
$$y(t) = k(1 - e^{-t/T})$$

#### Impuls (Delta Diraca)
Stosujemy przybliżenie prostokątne o jednostkowym polu. Aby całka z impulsu była równa 1 przy kroku dyskretyzacji $h$, wartość pierwszego elementu ciągu wejściowego musi wynosić:
$$u_0 = \frac{1}{h}, \quad u_n = 0 \text{ dla } n > 0$$
czyli:
$$y(t) = \frac{k}{T} e^{-t/T}$$



#### Wpływ kroku dyskretyzacji $h$
Dokładność i stabilność rozwiązania zależą od doboru kroku $h$:
1.  **Błąd metody:** Metoda Eulera jest metodą pierwszego rzędu, co oznacza, że błąd lokalny jest proporcjonalny do $h^2$, a błąd globalny do $h$.
2.  **Stabilność:** Dla tego konkretnego układu, metoda jawna staje się niestabilna (pojawiają się oscylacje), gdy krok przekracza wartość krytyczną:
    $$h > 2T$$
    W praktyce inżynierskiej przyjmuje się zazwyczaj $h \le \frac{T}{10}$, aby zapewnić wysoką wierność odwzorowania przebiegu analitycznego (za wikipedią).

---

### Zadanie 2.

#### Człon inercyjny II rzędu
Równanie różniczkowe (przy założeniu współczynnika tłumienia $\zeta = 1$, czyli układu krytycznego) ma postać:
$$T^2 \ddot{y}(t) + 2T\dot{y}(t) + y(t) = k u(t)$$
Aby rozwiązać je metodą Eulera, wprowadzamy zmienną pomocniczą $v(t) = \dot{y}(t)$. Otrzymujemy układ dwóch równań pierwszego rzędu:
1. $\dot{y}(t) = v(t)$
2. $\dot{v}(t) = \frac{1}{T^2} \left( k u(t) - 2Tv(t) - y(t) \right)$



#### Człon całkujący z inercją
Równanie operatorowe $G(s) = \frac{k}{s(Ts + 1)}$ odpowiada równaniu różniczkowemu:
$$T \ddot{y}(t) + \dot{y}(t) = k u(t)$$
Definiując prędkość wyjścia $v(t) = \dot{y}(t)$, otrzymujemy układ:
1. $\dot{y}(t) = v(t)$
2. $\dot{v}(t) = \frac{1}{T} \left( k u(t) - v(t) \right)$
Charakteryzuje się on tym, że po ustaniu wymuszenia prędkość $v(t)$ spada do zera (inercja), ale położenie $y(t)$ pozostaje na stałym poziomie (właściwość całkująca).

#### Implementacja numeryczna

W kodzie zastosowano schemat dyskretny dla każdego kroku $i$:
$$v_{i+1} = v_i + h \cdot \dot{v}_i$$
$$y_{i+1} = y_i + h \cdot v_i$$

#### Sinusoida
Standardowe wymuszenie pozwalające badać przesunięcie fazowe i tłumienie amplitudy przez inercję.
$$u_i = \sin(\omega \cdot t_i)$$

#### Impuls okresowy
Zastosowano mechanizm z operatorem modulo: `(i % period_steps) == 0`. 
Dzięki temu, co określoną liczbę kroków (okres), układ jest pobudzany przyblizoną deltą Diracka.

---

### Zadanie 3.

Dwukołowy robot mobilny (unicykl). Stan robota opisuje wektor stanu $\mathbf{x}(t) = [x_1(t), x_2(t), x_3(t)]^T$, gdzie:
- $x_1, x_2$ – współrzędne środka robota na płaszczyźnie,
- $x_3$ – kąt orientacji robota względem osi $X$ (kąt obrotu).

#### Model

Model robota dany jest układem równań różniczkowych zwyczajnych pierwszego rzędu:

$$
\begin{bmatrix}
\dot{x}_1(t) \\
\dot{x}_2(t) \\
\dot{x}_3(t)
\end{bmatrix} =
\begin{bmatrix}
\cos(x_3(t)) & 0 \\
\sin(x_3(t)) & 0 \\
0 & 1
\end{bmatrix}
\begin{bmatrix}
w_1(t) \\
w_2(t)
\end{bmatrix}
$$

Po rozpisaniu otrzymujemy:
- $\dot{x}_1 = w_1 \cdot \cos(x_3)$ — zmiana pozycji X w czasie.
- $\dot{x}_2 = w_1 \cdot \sin(x_3)$ — zmiana pozycji Y w czasie.
- $\dot{x}_3 = w_2$ — prędkość kątowa.

Zadawane wejście:
- $w_1$ – prędkość liniowa $[m/s]$,
- $w_2$ – prędkość kątowa $[rad/s]$.

#### Użycie w praktyce

Aby wyznaczyć pozycję robota metodami numerycznymi zmieniamy dziedzinę ciągłą na dyskretną z krokiem czasowym $h = \Delta t$. Korzystając z metody Eulera zakładamy, że pochodna jest stała w całym przedziale $[t, t+h]$.

w ogólności:
$$x_{n+1} = x_n + h \cdot f(t_n, x_n)$$

w naszym przypadku:
$$x_1(n+1) = x_1(n) + h \cdot (w_1 \cos(x_3(n)))$$
$$x_2(n+1) = x_2(n) + h \cdot (w_1 \sin(x_3(n)))$$
$$x_3(n+1) = x_3(n) + h \cdot w_2$$

---

### Zadanie 4.

Model opiera się na układzie dwóch liniowych równań różniczkowych zwyczajnych pierwszego rzędu, które opisują dynamikę portfela finansowego oraz zapasów towaru w czasie.

#### Równanie stanu konta $\dot{x}(t)$
$$\dot{x}(t) = rx(t) - hy(t) - p(t)v(t)$$
- **$rx(t)$**: Odpowiada za wzrost kapitału wynikający z oprocentowania (zysk na koncie).
- **$-hy(t)$**: Reprezentuje liniowy koszt składowania zależny od ilości posiadanej pszenicy.
- **$-p(t)v(t)$**: Wynik transakcji. Zauważmy, że jeśli $v(t) > 0$ (skup), saldo maleje. Jeśli $v(t) < 0$ (sprzedaż), iloczyn staje się dodatni i saldo rośnie.

#### Równanie stanu magazynu $\dot{y}(t)$
$$\dot{y}(t) = v(t)$$
To równanie definiuje $v(t)$ jako prędkość zmiany zapasów. Całkowita ilość pszenicy w czasie $t$ jest całką z funkcji sterującej $v(t)$.

#### Metoda numeryczna
Ponieważ wartości $v(t)$ i $p(t)$ są podawane przez użytkownika w dyskretnych odstępach czasu (dni), do rozwiązania układu zastosowano **metodę Eulera w przód** (ang. *Forward Euler method*).

Dla małego kroku czasu $\Delta t$, pochodną przybliżamy ilorazem różnicowym:
$$\dot{f}(t) \approx \frac{f(t + \Delta t) - f(t)}{\Delta t}$$

W zaimplementowanym kodzie przyjmujemy krok jednostkowy **$\Delta t = 1$ dzień**. Wzory rekurencyjne przyjmują postać:

1.  **Nowy stan magazynu:**
    $$y_{n+1} = y_n + v_n$$
2.  **Nowy stan konta:**
    $$x_{n+1} = x_n + (r_{day}x_n - h_{day}y_n - p_n v_n)$$


#### Parametryzacja
W modelu ciągłym parametry $r$ oraz $h$ są zazwyczaj podawane w skali roku. Aby zachować spójność z dyskretnym krokiem metody Eulera, użyto normalizacji:

- **Dzienny zysk:** $r_{day} = \frac{r_{annual}}{365}$
- **Dzienny koszt składowania:** $h_{day} = \frac{h_{annual}}{365}$

Dzięki temu symulacja poprawnie odzwierciedla upływ czasu w skali dniowej, zachowując stabilność numeryczną dla typowych wartości.

---

### Zadanie 5.

Dla modelu zadanego w Zadaniu 3. dodajemy dwie kolejune metody: RK-2 i RK-4. Pozwalają one z większa dokładnością przybliżyć ruch robota.

#### RK-2 (Metoda Midpoint)
Metoda ta poprawia dokładność Eulera poprzez wyznaczenie nachylenia w punkcie środkowym przedziału. Mozna to zobrazować jako "pół kroku" metodą Eulera, sprawdzenie tam orientacji robota $x_3$, i użycie nowej dokładniejszej orientacji do wykonania pełnego kroku z punktu startowego.

$$k_1 = f(t_n, x_n)$$
$$k_2 = f(t_n + \frac{h}{2}, x_n + \frac{h}{2}k_1)$$
$$x_{n+1} = x_n + h \cdot k_2$$


#### RK-4
Metoda zapewniająca największą precyzję z zaprezentowanych, stosuje ważoną średnią z czterech różnych przybliżeń nachylenia (pochodnej).Składowe (cztery nachylenia):

- $k_1 = f(x_n, u_n)$ – nachylenie na początku kroku (klasyczny Euler).

- $k_2 = f(x_n + \frac{h}{2}k_1, u_n)$ – nachylenie w połowie kroku, wyznaczone za pomocą $k_1$.

- $k_3 = f(x_n + \frac{h}{2}k_2, u_n)$ – ponownie nachylenie w połowie, ale wyznaczone za pomocą poprawionego $k_2$.

- $k_4 = f(x_n + h k_3, u_n)$ – nachylenie na końcu kroku, wyznaczone za pomocą $k_3$.

Ostateczny wzór:
$$\mathbf{x}_{n+1} = \mathbf{x}_n + \frac{h}{6}(k_1 + 2k_2 + 2k_3 + k_4)$$


