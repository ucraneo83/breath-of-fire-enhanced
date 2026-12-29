-- every general DMA of the opening: frame, pc, what -> where; plus brightness changes (mesenh)
local out,last,from=os.getenv("OUT"),tonumber(os.getenv("END")),tonumber(os.getenv("FROM") or "0")
local f=io.open(out.."/dma.txt","w"); local n=0; local vm,cg,vmain,br=0,0,0,-1
local M=emu.memType.snesMemory; local R=emu.read
local function each(a,fn) for _,b in ipairs({0x000000,0x800000}) do emu.addMemoryCallback(fn,emu.callbackType.write,b+a,b+a) end
  local ks={}; end
local function hook(a,fn) for b=0,0x3F do for _,h in ipairs({0,0x80}) do local x=((b+h)<<16)+a; emu.addMemoryCallback(fn,emu.callbackType.write,x,x) end end end
hook(0x2116,function(_,v) vm=(vm&0xFF00)|v end); hook(0x2117,function(_,v) vm=(vm&0xFF)|(v<<8) end); hook(0x2115,function(_,v) vmain=v end); hook(0x2121,function(_,v) cg=v end)
hook(0x2100,function(_,v) if v~=br and n>=from then f:write(string.format("f%d bright %02X\n",n,v)) end; br=v end)
hook(0x420B,function(_,v)
  if n<from or v==0 then return end
  local s=emu.getState()
  for c=0,7 do if v&(1<<c)~=0 then local b=0x4300+c*16
    local reg,src,sz=R(b+1,M),R(b+2,M)|(R(b+3,M)<<8)|(R(b+4,M)<<16),R(b+5,M)|(R(b+6,M)<<8)
    local to=(reg==0x18 or reg==0x19) and string.format("vram %04X inc %02X",vm,vmain) or reg==0x22 and string.format("cgram %02X",cg) or string.format("21%02X",reg)
    if reg~=0x04 then f:write(string.format("f%d %02X:%04X l%d %06X +%04X -> %s\n",n,s["cpu.k"],s["cpu.pc"],s["ppu.scanline"] or -1,src,sz,to)) end end end end)
local ld=os.getenv("LOAD"); local rd=not ld
if ld then emu.addMemoryCallback(function() if not rd then rd=true; local h=io.open(ld,"rb"); local s=h:read("a"); h:close(); emu.loadSavestate(s) end end,emu.callbackType.exec,0,0xFFFFFF) end
emu.addEventCallback(function() n=n+1; if n>=last then f:close(); emu.stop(0) end end,emu.eventType.endFrame)
