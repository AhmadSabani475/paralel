import math
import time
import multiprocessing as mp
import sys

# ----------------------------------------------------------------------
# FUNGSI DASAR & RANGE FINDER (Tidak Berubah)
# ----------------------------------------------------------------------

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
    if start <= 2:
        start = 2
    
    for num in range(start, end + 1):
        if is_prime(num):
            primes.append(num)
            
    return primes

# ----------------------------------------------------------------------
# FUNGSI PARALEL UTAMA (Diperbarui untuk Menerima num_processes)
# ----------------------------------------------------------------------

def parallel_prime_finder(max_num, num_processes):
    """
    Menggunakan multiprocessing untuk menemukan bilangan prima hingga max_num.
    Menerima num_processes sebagai input wajib.
    """
    print(f"[*] Batas bilangan: {max_num}")
    
    # ⚠️ Menggunakan nilai yang dimasukkan pengguna
    if num_processes < 1:
        num_processes = 1
    print(f"[*] Jumlah prosesor yang digunakan: {num_processes}")
    
    # 1. Menentukan Batas Rentang Tugas
    range_size = max_num // num_processes
    ranges = []
    
    for i in range(num_processes):
        start = i * range_size
        end = (i + 1) * range_size - 1
        
        if i == num_processes - 1:
            end = max_num
        
        actual_start = max(2, start + 1)
        ranges.append((actual_start, end))

    print(f"[*] Pembagian rentang tugas: {ranges}")
    
    start_time = time.time()
    
    # 2. Membuat Pool (Kumpulan) Proses dan Distribusi Tugas
    with mp.Pool(processes=num_processes) as pool:
        list_of_prime_lists = pool.map(find_primes_in_range, ranges)
        
    end_time = time.time()
    
    # 3. Penggabungan Hasil
    all_primes = []
    for sublist in list_of_prime_lists:
        all_primes.extend(sublist)
    
    # Hasil akhir
    print("\n==============================================")
    print(f"[+] Total waktu eksekusi: {end_time - start_time:.4f} detik")
    print(f"[+] Total bilangan prima ditemukan: {len(all_primes)}")
    print("==============================================")
    
    return all_primes

# ----------------------------------------------------------------------
# EKSEKUSI PROGRAM UTAMA (MODIFIKASI UNTUK INPUT GANDA)
# ----------------------------------------------------------------------

if __name__ == "__main__":
    
    # Menampilkan informasi jumlah core yang tersedia
    available_cores = mp.cpu_count()
    print(f"==============================================")
    print(f"Sistem ini memiliki {available_cores} core CPU logis.")
    print(f"Disarankan menggunakan jumlah core antara 1 hingga {available_cores}.")
    print(f"==============================================")

    try:
        # 1. Input Batas Bilangan
        max_num_str = input("[*] Masukkan batas bilangan prima (N): ")
        MAX_NUMBER = int(max_num_str)
        
        if MAX_NUMBER < 2:
            print("[!] Batas harus lebih besar dari 1.")
            sys.exit(1)
            
        # 2. Input Jumlah Core
        num_cores_str = input("[*] Masukkan jumlah core CPU yang akan digunakan: ")
        NUM_CORES = int(num_cores_str)
        
        if NUM_CORES < 1:
             print("[!] Jumlah core harus minimal 1. Menggunakan 1 core.")
             NUM_CORES = 1
        elif NUM_CORES > available_cores:
             print(f"[!] Peringatan: Anda meminta {NUM_CORES} core, namun hanya {available_cores} yang tersedia. Menggunakan {available_cores} core.")
             NUM_CORES = available_cores

        # Jalankan program paralel
        primes = parallel_prime_finder(MAX_NUMBER, NUM_CORES)
        
    except ValueError:
        print("\n[!] Input tidak valid. Harap masukkan bilangan bulat positif.")
    except Exception as e:
        print(f"\n[!] Terjadi kesalahan: {e}")