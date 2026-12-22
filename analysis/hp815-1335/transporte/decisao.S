.text
.global branch27
.type branch27,@function
branch27:
 push %rbp
 mov %rsi,%rbp
 mov %edx,%ecx
block:
 .incbin "CamAdjWz.dll",0x1a5b3,0x1a5f4-0x1a5b3
 mov $1,%eax
 pop %rbp
 ret
 .org block+(0x1a89e-0x1a5b3),0x90
 xor %eax,%eax
 pop %rbp
 ret
.section .note.GNU-stack,"",@progbits
