import math
import time
import multiprocessing as mp
from flask import Flask, render_template, request, jsonify, current_app

app = Flask(__name__)

# --- FUNGSI KOMPUTASI PARALEL (Sama dengan sebelumnya) ---

def is_prime(num):
    """Memeriksa apakah suatu bilangan adalah bilangan prima."""
    if num < 2:
        return False
    if num % 2 == 0:
        return num == 2
    
    limit = int(math.sqrt(num)) + 1
    for i in range(3, limit, 2):
        if num % i == 0:
            return False
    return True

def find_primes_in_range(start_end_tuple):
    """Fungsi yang akan dijalankan oleh setiap proses paralel."""
    start, end = start_end_tuple
    primes = []
    # Logika untuk memastikan 2 masuk jika rentang mencakupnya
    actual_start = max(2, start)
    
    for num in range(actual_start, end + 1):
        if is_prime(num):
            primes.append(num)
            
    return primes

def parallel_prime_finder_core(max_num, num_processes):
    """Logika inti komputasi paralel."""
    range_size = max_num // num_processes
    ranges = []
    
    for i in range(num_processes):
        start = i * range_size
        end = (i + 1) * range_size - 1
        
        if i == num_processes - 1:
            end = max_num
        
        # Penyesuaian rentang agar tidak ada 1
        actual_start = max(2, start + 1)
        ranges.append((actual_start, end))

    start_time = time.time()
    
    # Menggunakan Pool untuk menjalankan proses paralel
    with mp.Pool(processes=num_processes) as pool:
        list_of_prime_lists = pool.map(find_primes_in_range, ranges)
        
    end_time = time.time()
    
    all_primes = []
    for sublist in list_of_prime_lists:
        all_primes.extend(sublist)
    
    execution_time = end_time - start_time
    total_primes = len(all_primes)
    
    # Mengembalikan hasil sebagai dictionary
    return {
        "max_num": max_num,
        "num_processes": num_processes,
        "time": f"{execution_time:.4f} detik",
        "total_primes": total_primes,
        "primes_sample": all_primes[:10],  # Ambil 10 bilangan prima pertama
        "primes_ranges": ranges
    }

# --- ROUTING FLASK ---

@app.route('/', methods=['GET', 'POST'])
def index():
    available_cores = mp.cpu_count()
    results = None
    
    if request.method == 'POST':
        try:
            # Mengambil input dari formulir
            max_num = int(request.form['max_num'])
            num_cores = int(request.form['num_cores'])
            
            # Validasi Input
            if max_num < 2:
                raise ValueError("Batas harus lebih besar dari 1.")
            if num_cores < 1:
                num_cores = 1
            if num_cores > available_cores:
                num_cores = available_cores
            
            # Melakukan Komputasi Paralel
            results = parallel_prime_finder_core(max_num, num_cores)

        except ValueError as e:
            results = {"error": str(e)}
        except Exception as e:
            results = {"error": f"Terjadi kesalahan komputasi: {e}"}

    # Merender template dengan hasil (jika ada) dan data core
    return render_template('index.html', 
                           available_cores=available_cores, 
                           results=results)

if __name__ == '__main__':
    # Gunakan debug=True hanya saat pengembangan
    app.run(debug=False, port=5001)