"""Modular streetwear. Attachment frames match the existing articulated cast."""
def seam(a,b,mat,r=.006):
    strand([(*a,r),(*b,r)],mat)
def band(z,w,d,h,c):
    lathe([(z,w,d,0),(z+h,w,d,0)],c,24)
def pin(x,y,z,c=trim):
    oval(x,y,z,.011,.007,.011,c)
def placket(x,depth,n):
    for k in range(n):pin(x,depth,.091+k*.064)
def collar(z,r,c):
    for s in [-1,1]:
        strand([(s*.105,r-.057,z+.051,.027),(s*.072,r-.008,z,.031),(s*.041,r+.009,z-.061,.012)],c)
def flower(x,y,z):
    for j in range(5):
        t=j*tau/5
        oval(x+.019*cos(t),y,z+.019*sin(t),.011,.005,.014,trim,t)
    pin(x,y+.003,z,knit)
# Torso and shirt fronts
for i in range(1,17):
    slim=i in [3,7,8,10,12]
    bottom=.169 if slim else .194
    lathe([(-.036,bottom,.136,0),(.054,bottom,.144,0),(.261,.191,.146,0),(.389,.214,.138,0),(.458,.189,.121,0),(.498,.096,.091,0)],coat,20)
    lathe([(.46,.086,.081,0),(.567,.074,.073,0)],skin)
    band(.466,.124,.112,.022,trim if i in [2,5,11,14] else coat)
    if i in [2,5,11,14]:band(.002,bottom+.005,.147,.025,trim)
    if i in [2,11]:
        for j in range(5):band(.058+j*.072,.204,.149,.027,trim if i==2 else knit)
    if i in [3,4,6,7,8,9,12,15]:
        collar(.431,.139,trim if i in [6,8,12] else coat)
        seam((0,.148,.018),(0,.148,.417),shade(coat,.76),.008)
        placket(0,.155,5)
    if i==3:
        for s in [-1,1]:seam((.061*s,.137,.406),(0,.151,.336),trim,.012)
    if i in [4,15]:
        for s in [-1,1]:
            oval(.093*s,.131,.284,.058,.017,.071,shade(coat,.83))
            seam((s*.044,.149,.316),(s*.135,.135,.316),trim)
            pin(s*.091,.149,.297)
    if i in [6,12]:
        for s in [-1,1]:oval(s*.041,.162,.414,.052,.018,.034,knit,.17*s)
        pin(0,.189,.414)
        if i==12:
            for s in [-1,1]:seam((s*.119,.124,.399),(s*.13,.117,.047),knit,.019)
    if i==7:
        strand([(0,.157,.426,.033),(0,.165,.36,.016),(0,.167,.153,.039),(0,.164,.11,.007)],knit)
    if i==8:
        for s in [-1,1]:
            for z in [.107,.242,.357]:flower(s*.082,.137,z)
    if i==9:
        for j in range(6):band(.038+j*.064,.204,.149,.009,knit)
        for s in [-1,1]:
            for x in [.066,.139]:seam((s*x,.146-x*.19,.018),(s*x,.147-x*.19,.396),trim,.008)
    if i in [5,10,14]:
        for s in [-1,1]:
            seam((s*.159,.094,.416),(s*.151,.092,.03),trim,.022)
            if i==14:seam((s*.148,.104,.331),(0,.15,.194),knit,.021)
    if i==13:
        lathe([(.37,.226,.166,-.044),(.457,.229,.179,-.041),(.513,.164,.141,-.031)],knit)
        for s in [-1,1]:seam((s*.05,.157,.443),(s*.059,.169,.31),trim)
        oval(0,.144,.143,.137,.026,.071,shade(coat,.84))
    if i==16:
        for j in range(6):seam((-.148,.119,.063+j*.054),(.149,.116,.173+j*.054),trim,.01)
    finish('Shirt'+str(i))
# Open coats with independent sleeves
for i in range(1,10):
    hem=[0,-.041,-.196,-.348,-.022,.012,-.184,-.094,-.071,-.24][i]
    lapel=.042 if i in [3,5,8] else .093
    for s in [-1,1]:
        surface([[(s*(lapel+(w-lapel)*sin(t*pi/12)),d*cos(t*pi/12)-.01,z) for t in range(13)] for z,w,d in [(hem,.231,.182),(.164,.216,.186),(.399,.23,.179),(.466,.197,.139)]],knit)
        seam((s*lapel,.174,hem),(s*lapel,.173,.395),trim,.008)
        if i in [1,2,3,6,9]:
            strand([(s*.15,.137,.47,.043),(s*.113,.184,.365,.039),(s*lapel,.189,.199,.008)],shade(knit,.68))
            placket(s*.112,.175,3)
        if i in [4,5,7]:
            for j in range(5):oval(s*.142,.088,.043+j*.081,.105,.106,.055,shade(knit,.92+j*.017))
        if i in [2,3,5,8]:
            seam((s*.087,.186,.136),(s*.184,.123,.182),trim,.014)
        if i==9:flower(.127*s,.19,.293)
    oval(0,-.149,.249,.195,.051,.246,knit)
    if i==3:band(.11,.238,.193,.051,shade(knit,.76))
    if i==7:lathe([(.351,.246,.188,-.041),(.448,.269,.207,-.041),(.524,.184,.174,-.033)],trim)
    finish('Outer'+str(i))
lathe([(.034,.082,.089,0),(-.091,.083,.088,0),(-.249,.073,.073,0)],knit)
finish("JacketArm")
lathe([(.03,.073,.073,0),(-.211,.068,.068,0)],knit)
band(-.222,.071,.07,.035,trim)
finish("JacketCuff")
for i in range(1,7):
    length=[0,.42,.68,1.11,.893,1.23,.62][i]
    for k in range(2):
        rows=[]
        for h in ([0,.26,.69,.963] if not k else [.962,1.]):
            row=[]
            for j in range(25):
                t=j/12-1
                edge=.063*(j%4==0) if i==4 else -.074*abs(t) if i==3 else .032*t*t
                row.append((t*(.247+.192*h),-.173-.194*h+.037*cos(j*pi/2)+.072*t*t,.459-h*(length+edge)))
            rows.append(row)
        surface(rows,trim if k else (coat if i in [1,4] else knit),False,False)
    for s in [-1,1]:
        seam((s*.176,-.142,.451),(s*.158,.116,.44),knit,.024)
        oval(s*.154,.126,.441,.029,.016,.032,trim)
    if i in [3,6]:
        for s in [-1,1]:seam((0,-.286,.234),(.201*s,-.341,-.076),trim,.017)
    finish("Cape"+str(i))
# Thigh, calf and shoe components. The pivot at the knee is independent.
for i in range(1,13):
    shorts=i in [4,5,9,11]
    r=.083 if i in [1,3,8] else .098
    lathe([(.062,.101,.119,0),(-.052,.103,.117,0),(-.219,r,.102,0),(-.376,r*.95,.089,0)],skin if shorts else pants)
    if shorts:
        h=-.158 if i==9 else -.249
        lathe([(.071,.104,.127,0),(h,.104,.12,0)],pants)
        band(h,.106,.122,.023,trim)
        if i==5:flower(.016,.12,-.122)
    if i in [2,6,10]:
        oval(0,.094,-.163,.067,.029,.077,shade(pants,.87))
        seam((-.058,.118,-.131),(.058,.118,-.131),trim)
    if i in [3,7,8,12]:
        for x in ([-.027,.027] if i==8 else [0]):seam((x,.117,.011),(x,.089,-.361),trim,.006 if i!=7 else .014)
    finish("Leg"+str(i))
    w=.119 if i==12 else .071 if i in [1,3,8] else .088
    lathe([(.036,r*.967,.088,0),(-.122,r,.083,0),(-.321,w,.081,0),(-.367,w,.076,0)],skin if shorts else pants)
    if i in [6,7,10]:band(-.302,.093,.094,.04,trim)
    if i in [3,7,8,12]:seam((0,.09,-.006),(0,.086,-.315),trim)
    finish("Calf"+str(i))
for i in range(1,7):
    high=[0,-.234,-.135,-.048,-.164,-.083,-.203][i]
    band(-.353,.094,.096,.353+high,knit if i in [1,3,5] else trim)
    for j in range(1 if i<3 else 3):band(high-.019-j*.031,.096,.098,.014,trim if i in [1,3,5] else knit)
    finish("Sock"+str(i))
for i in [0,4,5,6,7,8,9,10,11,12]:
    color=ink if i in [0,4,8] else knit
    if i in [6,7]:
        oval(0,.051,-.377,.086,.157,.045,skin)
        for s in [-1,1]:seam((0,.143,-.339),(s*.084,.037,-.366),trim,.014)
        if i==7:band(-.329,.089,.093,.029,knit)
    else:
        oval(0,.066,-.366,.091,.166 if i==4 else .151,.064,color)
        band(-.38,.089,.088,.264 if i in [8,11] else .077,color)
        if i in [5,9,10,12]:
            for j in range(4):seam((-.049,.083+j*.021,-.301-j*.009),(.049,.083+j*.021,-.301-j*.009),trim)
        if i in [4,8,11]:seam((-.063,.133,-.311),(.063,.133,-.311),trim,.012)
        if i==12:flower(0,.163,-.321)
    oval(0,.066,-.407,.096,.172 if i==4 else .158,.026,trim if i in [9,10,12] else ink)
    finish('Shoe'+str(i))
for i in range(19,29):
    lathe([(.316,.271,.23,0),(.421,.254,.214,0),(.513,.149,.117,0),(.533,.065,.059,0)],hair)
    if i in [19,20,21,22]:
        for j in range(17):
            t=j*pi/16
            x=.253*cos(t)
            y=-.209*sin(t)
            strand([(x*.69,y*.78,.483,.054),(x,y,.323,.061),(x*1.05,y,.15,.059),(x*1.1,y-.02,.057 if i==19 else -.168,.052),(x*(1.21 if i==20 else .97),y-.03,-.041 if i==19 else -.268,.031)],shade(hair,.828+j%4*.052))
        if i==21:
            for j in range(8):oval(.152-.043*j,.183,.387,.064,.062,.088,hair,.48)
        if i==22:oval(0,-.048,.559,.145,.144,.126,hair)
    if i in [23,24,25]:
        for j in range(10):
            x=.192-.043*j
            oval(x,.142,.428+.032*cos(j),.073,.084,.129,hair,[-.85,.38,.98][i-23])
        if i==23:oval(0,-.186,.271,.256,.104,.178,hair)
        if i==24:
            for s in [-1,1]:oval(.249*s,-.05,.409,.062,.087,.113,hair)
        if i==25:strand([(-.21,.115,.39,.038),(-.057,.174,.473,.033),(.19,.127,.509,.028)],trim)
    if i in [26,27,28]:
        for j in range(11):
            x=(j-5)*.046
            strand([(x,.173,.355,.027),(x,.076,.544-.094*abs(j-5)/5,.041),(x,-.141,.519-.083*abs(j-5)/5,.044),(x,-.23,.245,.042),(x,-.234,[.142,-.146,.328][i-26],.022)],shade(hair,.868+.029*(j%4)))
        if i==28:oval(0,-.191,.537,.134,.114,.149,hair)
    finish('Cut'+str(i))
for i in range(6,14):
    if i in [6,7,8,9,10,11]:
        if i==6:lathe([(.341,.299,.261,0),(.468,.294,.264,0),(.589,.349,.301,0),(.644,.347,.3,0)],knit)
        if i==7:oval(.034,0,.427,.333,.291,.127,knit,-.168,n=22)
        if i==8:lathe([(.34,.303,.258,0),(.446,.28,.254,0),(.541,.216,.209,0)],knit)
        if i==9:lathe([(.332,.287,.252,0),(.508,.266,.229,0),(.598,.181,.172,0)],knit)
        if i==10:lathe([(.33,.291,.256,0),(.475,.261,.221,0),(.575,.081,.08,0)],trim)
        if i==11:lathe([(.327,.309,.259,0),(.487,.309,.246,0),(.529,.252,.208,0)],knit)
        band(.351,.31,.269,.049,trim if i!=10 else knit)
        if i in [6,8,9,10,11]:
            oval(0,0,.344,.366 if i==6 else .428,.362,.021,knit if i!=10 else trim,n=28)
        if i==8:flower(.176,.226,.409)
        if i==11:oval(0,.271,.412,.051,.021,.049,trim)
    if i==12:
        band(.324,.291,.268,.064,knit)
        oval(0,.241,.338,.278,.187,.021,trim,n=24)
    if i==13:
        band(.337,.298,.269,.074,trim)
        for j in range(8):
            t=j*pi/4
            strand([(.281*cos(t),.244*sin(t),.378,.051),(.293*cos(t),.258*sin(t),.526,.009)],trim)
    finish("Hat"+str(i))
for i in range(6,16):
    for s in [-1,1]:
        path=[]
        for j in range(25):
            a=j*pi/12
            power=[1,.35,.74,.47,.85][i%5]
            x=.109*s+.081*math_signed(cos(a),power)
            h=[.049,.066,.046,.081,.071][i%5]
            path.append((x,.286-.128*abs(x),.198+h*math_signed(sin(a),power)+(.167 if i in [8,13] else 0)*s*(x-s*.109),.007 if i in [6,8,9] else .012))
        strand(path,knit if i in [7,9,13,15] else trim if i in [6,10,14] else ink)
        seam((s*.184,.267,.213),(s*.268,0,.211),ink,.008)
        if i>=11:
            edge=[(x,y-.002,z) for x,y,z,_ in path[:-1]]
            surface([edge,[(x,y-.012,z) for x,y,z in edge]],['27303d','20465c','824060','4a3235','184846'][i-11])
            seam((s*.076,.289,.231),(s*.123,.286,.218),'bce3ed',.004)
    seam((-.033,.286,.214),(.033,.286,.214),ink,.009)
    finish('Specs'+str(i))
