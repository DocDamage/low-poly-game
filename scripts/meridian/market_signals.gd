extends RefCounted
## Performance signals extend the original stock, receipts and account books.
## Never create sales, stock, wages or funds by forecasting.
static func data(book:Dictionary)->Dictionary:
	var market:Dictionary=book.get_or_add("market_signals",{})
	market.get_or_add("days",{})
	market.get_or_add("quality",50.0)
	market.get_or_add("last_day",-1)
	return market

static func day_row(book:Dictionary,day:int)->Dictionary:
	var market:=data(book)
	var days:Dictionary=market.days
	for key in days.keys():
		if int(key)<day-13:days.erase(key)
	market.last_day=maxi(int(market.last_day),day)
	return days.get_or_add(str(day),{"sales":0,"shortages":0,"receipts":0,"delivered":0})

static func sale(book:Dictionary,day:int,amount:int)->void:
	var row:=day_row(book,day)
	row.sales+=1
	row.receipts+=maxi(0,amount)
	data(book).quality=minf(100.,float(data(book).quality)+.7)

static func shortage(book:Dictionary,day:int)->void:
	var row:=day_row(book,day)
	# Resident traffic can retry often; bound actual missed service signals per day.
	if row.shortages>=40:return
	row.shortages+=1
	data(book).quality=maxf(0.,float(data(book).quality)-.35)

static func delivery(book:Dictionary,day:int,units:int)->void:
	var row:=day_row(book,day)
	row.delivered+=maxi(0,units)

static func weekly(book:Dictionary,day:int)->Dictionary:
	var market:=data(book)
	var out={"sales":0,"shortages":0,"receipts":0,"delivered":0,"quality":market.quality,"tracked":not market.days.is_empty()}
	for key in market.days:
		if int(key)<day-6 or int(key)>day:continue
		for kind in ["sales","shortages","receipts","delivered"]:out[kind]+=int(market.days[key][kind])
	return out

static func score(book:Dictionary,day:int)->float:
	var row:=weekly(book,day)
	return (float(row.quality)-50.)*.12 if row.tracked else 0.

static func demand_grade(book:Dictionary,day:int)->String:
	var row:=weekly(book,day)
	if not row.tracked:return "Awaiting trading history"
	if row.shortages>row.sales:return "Supply constrained"
	if row.sales>=20:return "High demand"
	if row.sales>=6:return "Steady"
	return "Quiet"
