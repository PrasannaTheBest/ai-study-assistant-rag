# Operating Systems

## Processes and threads
A process is a running program with its own memory space. A thread is a unit of execution inside a process that shares memory with its sibling threads. Switching between threads is cheaper than switching between processes, because the memory map stays the same.

## CPU scheduling
Round robin is a scheduling method that gives each process a fixed time slice in turn. Shortest job first gives the lowest average waiting time but needs the run time in advance and can starve long jobs. Aging is a technique that raises the priority of waiting processes to prevent starvation.

## Deadlock
A deadlock is a situation where processes wait for each other forever. It needs four conditions at once: mutual exclusion, hold and wait, no preemption and circular wait. Breaking any one of them prevents it. The Banker's algorithm avoids deadlock by granting a request only if a safe order still exists.

## Memory management
Paging is a scheme that splits memory into fixed-size blocks so that a process need not be contiguous. A page fault is an interrupt raised when a program touches a page that is not in memory. Thrashing is a state where the system spends more time swapping pages than doing useful work.

## Synchronization
A race condition is a bug where the result depends on the timing of threads. A mutex is a lock that only one thread can hold at a time. A semaphore is a counter that limits how many threads can use a resource.
