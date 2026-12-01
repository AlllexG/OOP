
class Customer:
	def __init__(self, name, region="Центр"):
		if not name:
			raise ValueError("Имя клиента не должно быть пустым")
		self.name = name
		self.region = region
		self.bonus_balance = 0.0