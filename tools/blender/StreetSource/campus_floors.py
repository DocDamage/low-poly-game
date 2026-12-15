# (palette, ground plan, upper plan, upper height)
programs={
'SteamWorks':('iron','motor:18 turbines:23','control:16 office:15',12),
'GasWorks':('glass','turbines:24 motor:15','control:14 lab:14',9),
'Fission':('pearl','lobby:15 cinema:22','bench:18 reading:14',10),
'Geo':('jade','stone:15 turbines:24','control:14 lab:15',7),
'SunFarm':('glass','panels:42 motor:15','racks:16 control:14',4),
'SunCharge':('jade','motor:14 panels:21','racks:12 office:13',4),
'Breeze':('pearl','tower:14 motor:18','bench:14',69),
'HelixWind':('jade','sculpt:13 turbines:18','tower:13 garden:13',9),
'Hydro':('stone','pool:18 turbines:32','bench:35',34),
'Tide':('glass','pool:16 turbines:25','bench:24',10),
'Cache':('night','control:15 racks:25','motor:16 lab:15',8),
'Byte':('iron','control:19 racks:33','turbines:18 racks:15',14),
'Frost':('glass','control:14 racks:20','motor:16 control:13',20),
'Pear':('pearl','garden:25 studio:16','cinema:25 cafe:14',9),
'Gaggle':('garden','lobby:16 lab:21','forest:18 office:16',13),
'Macro':('glass','court:18 office:16','lab:14 racks:14',12),
'Mehta':('garden','cafe:16 lab:16','garden:25 bench:13',11),
'Amazing':('jade','forest:25 motor:19','racks:18 office:16',14),
'Envy':('night','art:15 lab:17','racks:24 office:14',12),
'TestLa':('iron','studio:15 motor:29','lab:19 racks:12',11),
'Pulse':('pearl','lobby:17 ward:18','lab:16 control:13',8),
'Kids':('garden','garden:21 ward:17','suite:16 reading:15',7),
'Neuro':('glass','lab:18 ward:17','control:16 lab:15',9),
'Recovery':('jade','pond:19 pool:16','suite:15 garden:14',7)}
for k,(palette,lower,upper,h) in programs.items():
    deck=k in ('Tide','Hydro','Breeze','HelixWind','Mehta')
    grounds=k in ('SunFarm','SunCharge','Recovery','Pear')
    a,b,c=registry[k]['tour']
    specs=[(a+' / '+b,1,32 if not grounds else 38,6 if h<10 else 9,'yard' if grounds else 'window',lower),
           (c,h,24 if not deck else 18,5,'deck' if deck else 'window',upper)]
    if k in ('Pulse','Kids','Neuro','Recovery'):
        for i in range({'Pulse':4,'Kids':2,'Neuro':6,'Recovery':1}[k]):
            specs.append((['Patient wing','Diagnostics','Family rooms','Teaching centre','Outpatient care','Research'][i],h+6+i*6,26,5,'window',['ward:17 ward:15','lab:17 office:16','suite:16 cafe:14','lecture:18 reading:14','lobby:16 ward:16','lab:18 stacks:16'][i]))
    building(k,palette,two,*specs)