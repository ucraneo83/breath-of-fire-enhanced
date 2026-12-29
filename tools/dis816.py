"""Small 65816 disassembler for a LoROM image. usage: dis816.py <rom> <bank:addr> <bytes> [m8|m16] [x8|x16]"""
import sys
N="BRK COP ORA ORA TSB ORA ASL ORA PHP ORA ASL PHD TSB ORA ASL ORA BPL ORA ORA ORA TRB ORA ASL ORA CLC ORA INC TCS TRB ORA ASL ORA JSR AND JSL AND BIT AND ROL AND PLP AND ROL PLD BIT AND ROL AND BMI AND AND AND BIT AND ROL AND SEC AND DEC TSC BIT AND ROL AND RTI EOR WDM EOR MVP EOR LSR EOR PHA EOR LSR PHK JMP EOR LSR EOR BVC EOR EOR EOR MVN EOR LSR EOR CLI EOR PHY TCD JML EOR LSR EOR RTS ADC PER ADC STZ ADC ROR ADC PLA ADC ROR RTL JMP ADC ROR ADC BVS ADC ADC ADC STZ ADC ROR ADC SEI ADC PLY TDC JMP ADC ROR ADC BRA STA BRL STA STY STA STX STA DEY BIT TXA PHB STY STA STX STA BCC STA STA STA STY STA STX STA TYA STA TXS TXY STZ STA STZ STA LDY LDA LDX LDA LDY LDA LDX LDA TAY LDA TAX PLB LDY LDA LDX LDA BCS LDA LDA LDA LDY LDA LDX LDA CLV LDA TSX TYX LDY LDA LDX LDA CPY CMP REP CMP CPY CMP DEC CMP INY CMP DEX WAI CPY CMP DEC CMP BNE CMP CMP CMP PEI CMP DEC CMP CLD CMP PHX STP JML CMP DEC CMP CPX SBC SEP SBC CPX SBC INC SBC INX SBC NOP XBA CPX SBC INC SBC BEQ SBC SBC SBC PEA SBC INC SBC SED SBC PLX XCE JSR SBC INC SBC".split()
A=("i8 ix i8 sr d d d dil - m - - a a a l r iy id siy d dx dx diy - ay - - a ax ax lx "
   "a ix l sr d d d dil - m - - a a a l r iy id siy dx dx dx diy - ay - - ax ax ax lx "
   "- ix i8 sr mv d d dil - m - - a a a l r iy id siy mv dx dx diy - ay - - l ax ax lx "
   "- ix rl sr d d d dil - m - - ia a a l r iy id siy dx dx dx diy - ay - - iax ax ax lx "
   "r ix rl sr d d d dil - m - - a a a l r iy id siy dx dx dy diy - ay - - a ax ax lx "
   "x ix x sr d d d dil - m - - a a a l r iy id siy dx dx dy diy - ay - - ax ax ay lx "
   "x ix i8 sr d d d dil - m - - a a a l r iy id siy d dx dx diy - ay - - ial ax ax lx "
   "x ix i8 sr d d d dil - m - - a a a l r iy id siy a dx dx diy - ay - - iax ax ax lx").split()
L={'-':0,'i8':1,'ix':1,'sr':1,'d':1,'dil':1,'a':2,'l':3,'r':1,'iy':1,'id':1,'siy':1,'dx':1,'dy':1,'diy':1,'ay':2,'ax':2,'lx':3,'rl':2,'mv':2,'ia':2,'iax':2,'ial':2}
F={'i8':'#$%02X','ix':'($%02X,X)','sr':'$%02X,S','d':'$%02X','dil':'[$%02X]','a':'$%04X','l':'$%06X','iy':'($%02X),Y','id':'($%02X)','siy':'($%02X,S),Y','dx':'$%02X,X','dy':'$%02X,Y','diy':'[$%02X],Y','ay':'$%04X,Y','ax':'$%04X,X','lx':'$%06X,X','ia':'($%04X)','iax':'($%04X,X)','ial':'[$%04X]'}
def dis(rom,bank,pc,n,m,x):
    end=pc+n; out=[]
    while pc<end:
        o=(bank&0x7F)*0x8000+pc-0x8000; op=rom[o]; k=A[op]; ln=L.get(k); 
        if k in('m','x'): w=m if k=='m' else x; ln=1 if w else 2
        v=int.from_bytes(rom[o+1:o+1+ln],'little'); 
        if k in('m','x'): t='#$%0*X'%(ln*2,v)
        elif k=='r': t='$%04X'%((pc+2+(v-256 if v>127 else v))&0xFFFF)
        elif k=='rl': t='$%04X'%((pc+3+v)&0xFFFF)
        elif k=='mv': t='$%02X,$%02X'%(v>>8,v&255)
        elif k=='-': t=''
        else: t=F[k]%v
        out.append("%02X:%04X  %-12s %s %s"%(bank,pc,rom[o:o+1+ln].hex(' '),N[op],t))
        if N[op]=='REP': m=m and not v&0x20; x=x and not v&0x10
        if N[op]=='SEP': m=m or bool(v&0x20); x=x or bool(v&0x10)
        if N[op] in('RTS','RTL','RTI','JMP','BRA','JML'): out.append('')
        pc+=1+ln
    return out
if __name__=='__main__':
    assert len(N)==256 and len(A)==256,(len(N),len(A)); b,a=sys.argv[2].split(':')
    print('\n'.join(dis(open(sys.argv[1],'rb').read(),int(b,16),int(a,16),int(sys.argv[3],0),'m16' not in sys.argv,'x8' in sys.argv)))
