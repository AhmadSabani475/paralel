from mpi4py import MPI

def selection_sort(arr):
    for i in range(len(arr)):
        min_idx = i
        for j in range(i + 1, len(arr)):
            if arr[j] < arr[min_idx]:
                min_idx = j
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
    return arr

comm = MPI.COMM_WORLD
rank = comm.Get_rank()
size = comm.Get_size()

if rank == 0:
    data = [50, 23, 9, 18, 61, 32, 12, 45]
    print(f"[Master] Data awal: {data}")
    chunks = [data[i::size] for i in range(size)]
else:
    chunks = None

chunk = comm.scatter(chunks, root=0)
sorted_chunk = selection_sort(chunk)
print(f"[Proses {rank}] Sorted chunk: {sorted_chunk}")
sorted_data = comm.gather(sorted_chunk, root=0)

if rank == 0:
    merged = [x for sub in sorted_data for x in sub]
    final_sorted = selection_sort(merged)
    print(f"[Master] Hasil akhir: {final_sorted}")
