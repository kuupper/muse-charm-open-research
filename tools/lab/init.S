// ARM64 Linux PID 1. Verify PID and uname with Linux syscalls before poweroff.
.section .text
.global _start
_start:
    mov x8, #172              // getpid
    svc #0
    cmp x0, #1
    b.ne fail
    sub sp, sp, #400
    mov x0, sp
    mov x8, #160              // uname
    svc #0
    cbnz x0, fail
    adr x1, prefix
    mov x2, #prefix_len
    bl output
    add x1, sp, #130          // release
    bl field
    adr x1, sep
    mov x2, #1
    bl output
    add x1, sp, #260          // machine
    bl field
    adr x1, suffix
    mov x2, #suffix_len
    bl output
    ldr w0, =0xfee1dead
    ldr w1, =0x28121969
    ldr w2, =0x4321fedc       // LINUX_REBOOT_CMD_POWER_OFF
    mov x3, #0
    mov x8, #142              // power off this VM
    svc #0
fail:
    mov x0, #1
    mov x8, #93
    svc #0
    b fail
field:
    mov x2, #0
1:  ldrb w3, [x1, x2]
    cbz w3, output
    add x2, x2, #1
    cmp x2, #65
    b.lo 1b
    b fail
output:
    mov x0, #1
    mov x8, #64               // write
    svc #0
    cmp x0, x2
    b.ne fail
    ret
.section .rodata
prefix: .ascii "LAB PID=1 Linux "
.equ prefix_len, .-prefix
sep: .ascii " "
suffix: .ascii " userspace OK\n"
.equ suffix_len, .-suffix
