-- writes to work ram addresses (WATCH, hex) and x at chosen pcs (EXEC, hex 24 bit), from FROM to END (mesenh)
local f=io.open(os.getenv("OUT").."/watch.txt","w"); local n,from,last=0,tonumber(os.getenv("FROM")),tonumber(os.getenv("END"))
local function s() local t=emu.getState(); return t,string.format("%02X:%04X",t["cpu.k"],t["cpu.pc"]) end
for a in string.gmatch(os.getenv("WATCH") or "","%x+") do local ad=tonumber(a,16)
  emu.addMemoryCallback(function(_,v) if n>=from then local t,p=s(); f:write(string.format("f%d %s [%s]=%02X d=%04X x=%04X y=%04X s=%04X\n",n,p,a,v,t["cpu.d"],t["cpu.x"],t["cpu.y"],t["cpu.sp"])) end end,emu.callbackType.write,ad,ad,emu.cpuType.snes,emu.memType.snesWorkRam) end
for a in string.gmatch(os.getenv("EXEC") or "","%x+") do local ad=tonumber(a,16)
  emu.addMemoryCallback(function() if n>=from then local t,p=s(); local sp=t["cpu.sp"]; local b={}; for i=1,9 do b[i]=string.format("%02X",emu.read(sp+i,emu.memType.snesWorkRam)) end; f:write(string.format("f%d exec %s a=%04X x=%04X y=%04X d=%04X stack %s\n",n,p,t["cpu.a"],t["cpu.x"],t["cpu.y"],t["cpu.d"],table.concat(b," "))) end end,emu.callbackType.exec,ad,ad) end
emu.addEventCallback(function() n=n+1; if n>=last then f:close(); emu.stop(0) end end,emu.eventType.endFrame)
