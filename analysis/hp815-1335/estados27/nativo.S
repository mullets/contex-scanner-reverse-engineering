.section .bss
.lcomm obj,17000
.lcomm q,1024
.lcomm mask,200000
.lcomm out,32
.lcomm input,200000
.text
.global _start
_start:
 xor %eax,%eax
 xor %edi,%edi
 mov $input,%esi
 mov $200000,%edx
 syscall
 mov input,%eax
 mov %eax,q+0x38
 add $input+24,%eax
 mov %eax,%ebp
 mov input+4,%eax
 mov %eax,q+0x24
 mov input+8,%eax
 mov %eax,q+0x4c
 mov input+20,%eax
 mov %eax,q+0x194
 movl $mask,q+0x188
 movl $q,obj+0x3ea0
 movl $input+24,obj+4
 mov $obj,%esi
 # Native x86-64. Recreate loop control and index arithmetic outside DLL slices.
 mov input+4,%eax
 mov $3,%ecx
 xor %edx,%edx
 div %ecx
 dec %eax
 mov %eax,%r8d
 .incbin "CamAdjWz.dll",0x19dc3,2
 mov $obj,%ecx
 cmp %eax,%edi
 mov %edi,%edx
 .incbin "CamAdjWz.dll",0x19e9f,0x19ebc-0x19e9f
loop1:
 inc %edx
 cmp %eax,%edx
 jl loop1-14
 mov obj+52,%eax
 mov %eax,out
 mov obj+60,%eax
 mov %eax,out+4
 mov $obj,%ebx
 mov %r8d,%eax
 .incbin "CamAdjWz.dll",0x1a028,2
 .incbin "CamAdjWz.dll",0x1a055,2
 .incbin "CamAdjWz.dll",0x1a0f0,0x1a11b-0x1a0f0
loop2:
 inc %edx
 cmp %eax,%edx
 jl loop2-11
 mov obj+52,%eax
 mov %eax,out+8
 mov obj+60,%eax
 mov %eax,out+12
 mov $obj+52,%ebp
 mov $obj,%edi
 mov input+16,%eax
decision:
 .incbin "CamAdjWz.dll",0x1a5ac,0x1a5f4-0x1a5ac
 ud2
.org decision+(0x1a89e-0x1a5ac),0x90
 .incbin "CamAdjWz.dll",0x1a89e,8
 mov %ecx,out+16
 mov %eax,out+20
 mov obj+16,%eax
 mov %eax,out+24
 movzbl mask(%ecx),%eax
 mov %eax,out+28
 mov $1,%eax
 mov $1,%edi
 mov $out,%esi
 mov $32,%edx
 syscall
 mov $60,%eax
 xor %edi,%edi
 syscall
