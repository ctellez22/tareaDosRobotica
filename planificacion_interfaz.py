#!/usr/bin/env python3
"""Interfaz gráfica simple para la planificación de ruta.

Usa Tkinter y el módulo `planificacion_logica.py` para calcular y mostrar la ruta.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Tuple, Optional, List, Set
import planificacion_logica as logic


def parse_pos(s: str) -> Tuple[int, int]:
    r, c = s.split(',')
    return int(r.strip()), int(c.strip())


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title('Solución')

        frm = ttk.Frame(root, padding=8)
        frm.grid(row=0, column=0, sticky='nw')

        ttk.Label(frm, text='F (filas)').grid(row=0, column=0)
        self.rows = tk.IntVar(value=10)
        ttk.Entry(frm, textvariable=self.rows, width=6).grid(row=0, column=1)

        ttk.Label(frm, text='C (columnas)').grid(row=1, column=0)
        self.cols = tk.IntVar(value=15)
        ttk.Entry(frm, textvariable=self.cols, width=6).grid(row=1, column=1)

        ttk.Label(frm, text='Inicio r,c').grid(row=2, column=0)
        self.start = tk.StringVar(value='0,0')
        ttk.Entry(frm, textvariable=self.start, width=12).grid(row=2, column=1)

        ttk.Label(frm, text='Meta r,c').grid(row=3, column=0)
        self.goal = tk.StringVar(value='9,14')
        ttk.Entry(frm, textvariable=self.goal, width=12).grid(row=3, column=1)

        ttk.Label(frm, text='N (obstáculos)').grid(row=4, column=0)
        self.n = tk.IntVar(value=30)
        ttk.Entry(frm, textvariable=self.n, width=6).grid(row=4, column=1)

        ttk.Button(frm, text='Resolver', command=self.solve).grid(row=5, column=0, columnspan=2, pady=6)

        # Output: text area for initial/final states and canvas for graphic
        self.text = tk.Text(root, width=40, height=20)
        self.text.grid(row=0, column=1, rowspan=2, padx=(8,0), sticky='n')

        self.canvas = tk.Canvas(root, width=480, height=480, bg='white')
        self.canvas.grid(row=1, column=0, sticky='s')

    def solve(self) -> None:
        try:
            rows = int(self.rows.get())
            cols = int(self.cols.get())
            start = parse_pos(self.start.get())
            goal = parse_pos(self.goal.get())
            n = int(self.n.get())
            # seed removed per user request
        except Exception as e:
            messagebox.showerror('Error', str(e))
            return

        if not (0 <= start[0] < rows and 0 <= start[1] < cols):
            messagebox.showerror('Error', 'Inicio fuera de rango')
            return
        if not (0 <= goal[0] < rows and 0 <= goal[1] < cols):
            messagebox.showerror('Error', 'Meta fuera de rango')
            return

        forbidden: Set[Tuple[int,int]] = {start, goal}
        ocupadas = logic.generar_obstaculos(rows, cols, n, forbidden)
        cuad = logic.Cuadricula(rows, cols, ocupadas)
        camino = cuad.encontrar_camino(start, goal)

        # show initial state
        inicial = logic.render_ascii(rows, cols, ocupadas, start, goal)
        self.text.delete('1.0', tk.END)
        self.text.insert(tk.END, 'Estado inicial:\n')
        self.text.insert(tk.END, inicial + '\n\n')

        if camino is None:
            self.text.insert(tk.END, 'No existe solución.\n')
            # draw only initial grid (no path)
            self.draw(rows, cols, ocupadas, start, goal, None)
            return

        # show final state with path
        final = logic.render_ascii(rows, cols, ocupadas, start, goal, camino)
        self.text.insert(tk.END, 'Estado final (camino encontrado):\n')
        self.text.insert(tk.END, final + '\n')
        # draw final with path
        self.draw(rows, cols, ocupadas, start, goal, camino)

    def draw(self, rows: int, cols: int, ocupadas: Set[Tuple[int,int]], inicio: Tuple[int,int], objetivo: Tuple[int,int], camino: Optional[List[Tuple[int,int]]]) -> None:
        self.canvas.delete('all')
        w = self.canvas.winfo_width() or 480
        h = self.canvas.winfo_height() or 480
        cell_w = w / cols
        cell_h = h / rows
        s = min(cell_w, cell_h)

        path_set = set(camino) if camino else set()

        for r in range(rows):
            for c in range(cols):
                x1 = c * s
                y1 = r * s
                x2 = x1 + s
                y2 = y1 + s
                p = (r, c)
                if p == inicio:
                    color = 'green'
                elif p == objetivo:
                    color = 'red'
                elif p in path_set and p != inicio and p != objetivo:
                    color = 'lightblue'
                elif p in ocupadas:
                    color = 'black'
                else:
                    color = 'white'
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline='gray')


def main() -> None:
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == '__main__':
    main()
