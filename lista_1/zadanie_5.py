import matplotlib.pyplot as plt
import numpy as np

def generuj_wykres():
    print("--- Generator Wykresów Funkcji ---")
    
    # 1. Pobieranie przedziału od użytkownika
    try:
        start = float(input("Podaj początek przedziału x (np. 0): "))
        stop = float(input("Podaj koniec przedziału x (np. 20): "))
    except ValueError:
        print("Błąd: Podaj poprawne liczby.")
        return

    # 2. Wygładzenie funkcji - zwiększenie liczby punktów (np. 500)
    x = np.linspace(start, stop, 500)

    # Definicje dostępnych funkcji
    dostepne_funkcje = {
        '1': ('y = x', x),
        '2': ('y = sin(x)', np.sin(x)),
        '3': ('y = cos(x)', np.cos(x)),
        '4': ('y = x^3', x**3)
    }

    print("\nWybierz funkcje do wyświetlenia (wpisz numery po przecinku, np. 1,2,4):")
    for klucz, (label, _) in dostepne_funkcje.items():
        print(f"{klucz}. {label}")
    
    wybor = input("Twój wybór: ").split(',')
    
    # Tworzenie wykresu
    fig, ax = plt.subplots(figsize=(10, 6))
    
    narysowano_cokolwiek = False

    for klucz in wybor:
        klucz = klucz.strip()
        if klucz in dostepne_funkcje:
            label, y_data = dostepne_funkcje[klucz]
            
            # 3. Zapytanie o kolor dla każdej wybranej funkcji
            kolor = input(f"Podaj kolor dla {label} (np. red, blue, green, black): ")
            
            try:
                ax.plot(x, y_data, color=kolor, label=label)
                narysowano_cokolwiek = True
            except ValueError:
                print(f"Błąd: Kolor '{kolor}' nie jest rozpoznawany. Użyto domyślnego.")
                ax.plot(x, y_data, label=label)
                narysowano_cokolwiek = True

    if narysowano_cokolwiek:
        ax.set_xlabel('x')
        ax.set_ylabel('y')
        ax.set_title("Zindywidualizowany Wykres Funkcji")
        ax.legend()
        ax.grid(True, linestyle='--', alpha=0.7)
        plt.show()
    else:
        print("Nie wybrano żadnej poprawnej funkcji do wyświetlenia.")

if __name__ == "__main__":
    generuj_wykres()