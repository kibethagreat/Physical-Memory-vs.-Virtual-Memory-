# Physical Memory vs. Virtual Memory — A Tkinter Demo

This project is a small, visual sandbox for a core operating-systems idea: the difference between **physical memory** (the actual RAM chips in your machine) and **virtual memory** (the private, isolated address space the OS hands to each process). Two BMP images load incrementally into two side-by-side Tkinter panels — "Program A" and "Program B" — so you can *watch* memory being written to, chunk by chunk, in real time.

The repo actually contains two versions of this demo, and comparing them is the whole point of this README.

## The two mental models

### Version 1 — one shared buffer (`physical_memory`)

```python
MEMORY_SIZE = 2048000
physical_memory = bytearray(MEMORY_SIZE)
```

In the earlier version of this script, there is **only one array**, and Program A and Program B are just given different numeric offsets into it:

```python
run_program_A("Program A", root, 0, process_A_data, width, height)
run_program_B("Program B", root, MEMORY_SIZE // 2, process_B_data, width, height)
```

This is a simplified model of **physical memory**: one flat, finite block of bytes that every running program has to share and carve up by address. There's no protection here — if Program A's offset and Program B's offset ever overlap, or if a slice assignment writes the wrong number of bytes and shifts the buffer, one program's data silently corrupts the other's. That's exactly what the `increamental_load_to_memory_A` function in this version does on purpose: it copies bytes from Program B's data directly into Program A's region of `physical_memory`, visibly overwriting A's image as B loads. It's a deliberate demonstration of what happens when two processes are allowed to read and write the same physical addresses with no isolation layer between them.

### Version 2 — private virtual memory per process

```python
PROCESS_VIRTUAL_MEMORY_SIZE = 1024000
physical_memory = bytearray(MEMORY_SIZE)
process_A_memory = bytearray(PROCESS_VIRTUAL_MEMORY_SIZE)
process_B_memory = bytearray(PROCESS_VIRTUAL_MEMORY_SIZE)
```

The later version of the script gives each process its **own separate bytearray**, and every read/write function branches on a `process_letter` argument to decide which buffer to touch:

```python
def store_white_image_to_memory(width, height, process_letter):
    ...
    if process_letter == 'A':
        process_A_memory[:len(white_bmp_data)] = white_bmp_data
    else:
        process_B_memory[:len(white_bmp_data)] = white_bmp_data
```

This is a simplified model of **virtual memory**. Each process behaves as if it has its own dedicated `1,024,000`-byte address space starting at position `0` — `process_A_memory[0]` and `process_B_memory[0]` are two completely different locations in real RAM, but from inside either process's own code, they both just look like "the start of my memory." Program A can never accidentally write into Program B's buffer (or vice versa) no matter what offset math it does internally, because they are, physically, two separate Python objects. That's the core guarantee real virtual memory gives you: **process isolation**.

## How this maps to what actually happens on a real computer

| In this demo | In a real OS |
|---|---|
| `physical_memory` (Version 1) | Physical RAM — one shared, finite resource across the whole machine |
| `process_A_memory` / `process_B_memory` (Version 2) | Each process's virtual address space — private and isolated |
| Passing a numeric `offset` into a shared array | A raw physical address, with no protection |
| A separate bytearray per `process_letter` | A separate page table per process, mapping virtual addresses to physical frames |
| Manually copying bytes between `process_B_memory` and `physical_memory` | The Memory Management Unit (MMU) translating a virtual address to a physical one on every access |

The real mechanism that makes Version 2's model possible on actual hardware is **paging**: both virtual memory and physical RAM are divided into fixed-size blocks (pages and frames), and a per-process page table records which physical frame backs each virtual page. When your CPU executes an instruction that touches memory, dedicated hardware — the MMU — intercepts the virtual address and looks up (or caches, via the TLB) the physical frame it actually corresponds to. The process itself never sees or touches a physical address directly; it only ever deals in virtual ones. That's precisely the boundary `process_A_memory` and `process_B_memory` are standing in for here — two processes can both write to "address 0" and never step on each other, because the OS maps each one's "address 0" somewhere different in real RAM.

One thing worth noticing: Version 2 as written doesn't yet include a translation step back into `physical_memory` — each process's bytearray is self-contained, and `physical_memory` sits unused. A natural next step for this project would be to add a simple "page table" (e.g., a dict mapping each process's virtual offsets to real offsets inside `physical_memory`) so that loading an image actually *does* route through a shared physical buffer via translated addresses — closing the loop between the two models above.

## Why the images "glitch" in Version 1

If you run the Version 1 script long enough, you'll see Program A's image get partially overwritten by fragments of Program B's — bands of the wrong picture bleeding into the right one. That's not a rendering bug; it's the visual signature of **no memory protection**: two independent chunks of program logic writing into the same physical address range. Version 2 exists specifically to show the fix — give each process its own memory, and that kind of cross-contamination becomes structurally impossible rather than something you have to avoid through careful offset bookkeeping.

## Further reading / watching

For deeper, hardware-level dives into how memory and low-level systems actually behave in practice (DRAM internals, memory layout quirks, reverse-engineering war stories), **LaurieWired**'s YouTube channel is a good next stop if you want to go past the conceptual model this demo builds and see the real hardware and OS mechanics underneath it.

## Running it

```bash
python3 physical_memory.py
python3 virtual_memory.py
```

Each program panel starts with a blank white placeholder image, then fills in its BMP incrementally in 5,000-byte chunks every ~100ms, so you can watch the load happen live rather than seeing the finished image appear all at once.
