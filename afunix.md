AF_UNIX: my favourite address family

Docker Desktop has recently released a new VMM, optimized for running containers
(link to the release blog)
There are lots of great new features, including better support for shared AF_UNIX
sockets!

What is it: local-only sockets for interprocess communication bound to filesystem paths e.g. /var/run/docker.sock

Why use them:
1. guaranteed local only. No accidental exposure on the LAN or Internet` 
2. re-use existing filesystem permissions. No accidental blocking by host firewall software
3. work fine on Linux, Mac and even Windows! (since <insert release where Windows added support>)

<insert example showing docker run and netcat-openbsd>

Minor gotcha: busybox netcat doesn't support them (verify this)

Less minor gotcha: path length
The socket address structs have limited buffer space, so the path + trailing NULL has to fit in 108 bytes on Linux and Windows, but 104 on macOS.

Work around by:
- pthread_chdir_np on Mac? (watch out for languages with green threads)
- /proc/ path on Linux?
- \?? symlinks on windows?

Gotcha: abstract sockets (insert description). These are bound to the network namespace. Insert reference to containerd issue with abstract sockets if we can find it.

Gotcha: docker desktop support (until now)
On a single Linux kernel sockets just work. In docker desktop there is a microVM
(link to microVM post) which means there are 2 kernels. The filesystem is shared over
FUSE/virtiofs but Linux is not plan9, and the sockets are a different kernel subsystem
so they don't work.

Docker Desktop now has a custom VMM which fills in this gap. It has a custom virtiofs
server, a custom kernel and a custom userspace agent which together can create the
illusion that AF_UNIX sockets really are shared with the VM as if this was a plan9
system.

