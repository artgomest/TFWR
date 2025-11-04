# 🌾 CONFIGURAÇÃO DAS PLANTAS (Entidade, Umidade alvo, Tipo de solo)
plant_configs = [
	(Entities.Grass,   0.4, Grounds.Grassland),
	(Entities.Tree,    0.5, Grounds.Grassland),
	(Entities.Carrot,  0.8, Grounds.Soil),
	(Entities.Pumpkin, 0.9, Grounds.Soil)
]

# você pode adicionar mais assim:
# plant_configs.append((Entities.Wheat, 0.7, Grounds.Soil))


# 🧮 CALCULA O QUADRANTE AUTOMATICAMENTE
def ceil_sqrt(n):
	c = 1
	while c * c < n:
		c = c + 1
	return c

def get_target_entity(x, y):
	size = get_world_size()
	total = len(plant_configs)

	cols = ceil_sqrt(total)
	rows = (total + cols - 1) // cols

	zone_w = size // cols
	zone_h = size // rows

	col = x // zone_w
	row = y // zone_h

	if col >= cols:
		col = cols - 1
	if row >= rows:
		row = rows - 1

	idx = row * cols + col
	if idx >= total:
		idx = total - 1

	entity, moisture, ground_type = plant_configs[idx]
	return entity, moisture, ground_type


# 💧 IRRIGAÇÃO SEGURA
def water_until(threshold=0.75):
	tries = 0
	prev = get_water()
	while get_water() < threshold and tries < 6:
		if num_items(Items.Water) <= 0:
			break
		if not use_item(Items.Water):
			break
		now = get_water()
		if now <= prev:
			break
		prev = now
		tries = tries + 1


# 🌿 FERTILIZANTE INTELIGENTE
def maybe_fertilize():
	if num_items(Items.Fertilizer) > 5:
		use_item(Items.Fertilizer)
	if num_items(Items.Weird_Substance) > 5:
		use_item(Items.Weird_Substance)


# 🧱 GARANTE QUE O SOLO É DO TIPO DESEJADO
def ensure_ground(desired):
	tries = 0
	while get_ground_type() != desired and tries < 3:
		till()
		tries = tries + 1


# 🔧 PREPARO E PLANTIO SEGURO
def prepare_and_plant(entity, ground, correct_entity, moisture_target, desired_ground):
	# Corrige planta errada ou madura
	if entity != None:
		if entity != correct_entity or can_harvest():
			harvest()
			till()
			entity = None
			ground = get_ground_type()

	# Garante que o solo está correto antes de plantar
	ensure_ground(desired_ground)
	ground = get_ground_type()

	# Irrigação se for solo arado
	if desired_ground == Grounds.Soil:
		water_until(moisture_target)

	# Fertilizante
	maybe_fertilize()

	# Plantio final
	plant(correct_entity)


# 🔁 PROCESSAMENTO DO TILE
def process_tile():
	ground = get_ground_type()
	entity = get_entity_type()
	x = get_pos_x()
	y = get_pos_y()

	correct_entity, target_moisture, ground_type = get_target_entity(x, y)
	prepare_and_plant(entity, ground, correct_entity, target_moisture, ground_type)


# 🚶 MOVIMENTO (zigue-zague)
def step(direction):
	moved = move(direction)
	if not moved:
		pass


# 🔂 LOOP PRINCIPAL
while True:
	width = get_world_size()
	height = get_world_size()
	go_east = True

	for _ in range(height):
		process_tile()

		for _ in range(width - 1):
			if go_east:
				step(East)
			else:
				step(West)
			process_tile()

		step(South)
		go_east = not go_east
