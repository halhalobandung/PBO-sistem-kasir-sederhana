import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

class Database:
    def __init__(self):
        self.conn = sqlite3.connect("kasir.db")
        self.cursor = self.conn.cursor()
        self.create_table()

    def create_table(self):
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS barang (
            id_barang INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT,
            harga INTEGER,
            stok INTEGER
        )    
        """)
        self.conn.commit()

    def lihat(self):
        self.cursor.execute("SELECT * FROM barang")
        return self.cursor.fetchall()

    def tambah(self, barang):
        self.cursor.execute("""
            INSERT INTO barang (nama, harga, stok) VALUES (?, ?, ?)
            """, (barang.nama, barang.harga, barang.stok)
        )
        self.conn.commit()

    def update(self, barang):
        self.cursor.execute("""
            UPDATE barang
            SET nama = ?, harga = ?, stok = ?
            WHERE id_barang = ?
        """, (barang.nama, barang.harga, barang.stok, barang.id_barang))
        self.conn.commit()

    def hapus(self, id_barang):
        self.cursor.execute("""
        DELETE FROM barang WHERE id_barang = ?
        """,(id_barang,)
        )
        self.conn.commit()

    def clear(self):
        self.cursor.execute("DELETE FROM barang")
        self.conn.commit()


class Barang:
    def __init__(self, nama, harga, stok, id_barang = None):
        self.id_barang = id_barang
        self.nama = nama
        self.harga = harga 
        self.stok = stok

class Tampilan:
    def __init__(self, root):
        self.db = Database()
        self.selected_id = None

        root.title("Sistem Kasir")
        root.geometry("450x550")

        tk.Label(root, text="SISTEM KASIR", font=("Arial", 16, "bold")).pack(pady=10)

        tk.Label(root, text="Nama").pack()
        self.entry_nama = tk.Entry(root)
        self.entry_nama.pack()

        tk.Label(root, text="Harga").pack()
        self.entry_harga = tk.Entry(root)
        self.entry_harga.pack()

        tk.Label(root, text="Stok").pack()
        self.entry_stok = tk.Entry(root)
        self.entry_stok.pack()

        frame_tombol = tk.Frame(root)
        frame_tombol.pack(pady=10)

        tk.Button(frame_tombol, text="Tambah", command=self.tambah).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_tombol, text="Update", command=self.update).pack(side=tk.LEFT,padx=5)
        tk.Button(frame_tombol, text="Hapus", command=self.hapus).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_tombol, text="Clear", command=self.clear_all).pack(side=tk.LEFT, padx=5)

        self.tree = ttk.Treeview(root, columns=("ID", "Nama", "Harga", "Stok"), show="headings", selectmode="browse")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Nama", text="Nama")
        self.tree.heading("Harga", text="Harga")
        self.tree.heading("Stok", text="Stok")
        self.tree.pack(fill=tk.BOTH, expand=True, pady=10)

        self.tree.bind("<ButtonRelease-1>", self.select_item)

        self.refresh_table()

    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for data in self.db.lihat():
            self.tree.insert("", tk.END, values=data)

    def tambah(self):
        nama = self.entry_nama.get()
        harga = self.entry_harga.get()
        stok = self.entry_stok.get()

        if not nama or not harga or not stok:
            messagebox.showerror("Error", "Semua data harus diisi!")
            return
        
        barang = Barang(nama, int(harga), int(stok))
        self.db.tambah(barang)
        self.refresh_table()
        self.clear_entry()

    def update(self):
        if self.selected_id is None:
            messagebox.showerror("Warning", "Pilih data terlebih dahulu")
            return
        
        barang = Barang(
            self.entry_nama.get(),
            int(self.entry_harga.get()), 
            int(self.entry_stok.get()),
            self.selected_id
        )
        self.db.update(barang)
        self.refresh_table()
        self.clear_entry()

    def hapus(self):
        if self.selected_id is None:
            messagebox.showerror("Warning", "Pilih data terlebih dahulu")
            return
        
        self.db.hapus(self.selected_id)
        self.refresh_table()
        self.clear_entry()

    def clear_all(self):
        if messagebox.askyesno("Konfirmasi", "Hapus Semua Data?"):
            self.db.clear()
            self.refresh_table()

    def select_item(self, event):
        selected = self.tree.selection()
        values = self.tree.item(selected, "values")
        if not selected:
            return
        
        item = selected[0]
        values = self.tree.item(item, "values")

        self.selected_id = int(values[0])

        self.entry_nama.delete(0, tk.END)
        self.entry_harga.delete(0, tk.END)
        self.entry_stok.delete(0, tk.END)

        self.entry_nama.insert(0, values[1])
        self.entry_harga.insert(0, values[2])
        self.entry_stok.insert(0, values[3])

    def clear_entry(self):
        self.selected_id = None
        self.entry_nama.delete(0, tk.END)
        self.entry_harga.delete(0, tk.END)
        self.entry_stok.delete(0, tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = Tampilan(root)
    root.mainloop()