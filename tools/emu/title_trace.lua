-- who writes the title: vram ranges, palettes, brightness and scroll, each writer pc once per range (mesenh)
local out,last=os.getenv("OUT"),tonumber(os.getenv("END")); local f=io.open(out.."/trace.txt","w"); local n,seen=0,{}
local function st() local s=emu.getState(); return string.format("%02X:%04X",s["cpu.k"],s["cpu.pc"]),s end
local function on(tag,a,v)
  local pc,s=st(); local k=tag..pc
  if not seen[k] then seen[k]={first=n,cnt=0,lo=a,hi=a}; f:write(string.format("f%d %s first by %s addr %04X val %02X line %d d=%04X db=%02X\n",n,tag,pc,a,v,s["ppu.scanline"] or -1,s["cpu.d"],s["cpu.dbr"] or -1)) end
  local e=seen[k]; e.cnt=e.cnt+1; e.last=n; if a<e.lo then e.lo=a end; if a>e.hi then e.hi=a end
end
for r in string.gmatch(os.getenv("VR"),"[^,]+") do local t,a,b=string.match(r,"(%w+):(%x+)-(%x+)")
  emu.addMemoryCallback(function(ad,v) on("vram "..t,ad,v) end,emu.callbackType.write,tonumber(a,16),tonumber(b,16),emu.cpuType.snes,emu.memType.snesVideoRam) end
emu.addMemoryCallback(function(ad,v) on("cgram",ad,v) end,emu.callbackType.write,0,511,emu.cpuType.snes,emu.memType.snesCgRam)
for _,r in ipairs({0x2100,0x2105,0x210E,0x2110,0x212C,0x420C}) do emu.addMemoryCallback(function(ad,v) on(string.format("reg %04X=%02X",r,(r==0x2100) and (v&0x80) or v),ad,v) end,emu.callbackType.write,r,r) end
emu.addEventCallback(function() n=n+1
  if n>=last then f:write("\nsummary\n"); for k,e in pairs(seen) do f:write(string.format("%s: %d writes, frames %d-%d, addr %04X-%04X\n",k,e.cnt,e.first,e.last,e.lo,e.hi)) end; f:close(); emu.stop(0); emu.exit(0) end
end,emu.eventType.endFrame)
