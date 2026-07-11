import aiohttp  # A library for asynchronous HTTP requests
from datetime import datetime, timedelta
import asyncio
import random



class Pokemon:
    pokemons = {}
    # Object initialisation (constructor)
    def __init__(self, pokemon_trainer):
        self.pokemon_trainer = pokemon_trainer
        self.pokemon_number = 890
        self.name = None
        self.first_attack = True
        self.last_feed_time = datetime.now()

        self.level = 1
        self.exp = 0
        self.hp = 0
        self.power = 0
        if pokemon_trainer not in Pokemon.pokemons:
            Pokemon.pokemons[pokemon_trainer] = self
        else:
            self = Pokemon.pokemons[pokemon_trainer]

    async def get_name(self):
        # An asynchronous method to get the name of a pokémon via PokeAPI
        url = f'https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}'  # URL API for the request
        async with aiohttp.ClientSession() as session:  # Opening an HTTP session
            async with session.get(url) as response:  # Sending a GET request
                if response.status == 200:
                    data = await response.json()  # Receiving and decoding JSON response
                    return data['forms'][0]['name']  # Returning a Pokémon's name
                else:
                    return "Pikachu"  # Return the default name if the request fails

    async def info(self):
        # A method that returns information about the pokémon
        if not self.name:
            self.name = await self.get_name()  # Retrieving a name if it has not yet been uploaded
        self.hp, self.power = await self.get_hp_attack()
        stats = await self.show_stats()


        return f"""
Name : {self.name}
HP : {self.hp}
Attack : {self.power}
Level : {self.level}
Exp : {self.exp}/100

{stats}

"""  # Returning the string with the Pokémon's name

    async def show_img(self):
        # An asynchronous method to retrieve the URL of a pokémon image via PokeAPI
        url = f'https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}'
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    return data["sprites"]["other"]["showdown"]["front_shiny"]
                else:
                    return None
                
    async def show_stats(self):
        url = f'https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}'
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:  # Sending a GET request
                if response.status == 200:
                    data = await response.json()
                    stats = ""
                    for stat in data ["stats"]:
                        stats += f'{stat["stat"]["name"]}:{stat["base_stat"]}\n'
                    return stats
                else:
                    return "The pokemon doesnt have a valid stats."

    async def get_hp_attack(self):
        url = f'https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}'
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    hp = 0 # Default Value
                    attack = 0
                    for stat in data["stats"]:
                        if stat["stat"]["name"] == "hp":
                            hp = stat["base_stat"]
                        elif stat["stat"]["name"] == "attack":
                            attack = stat["base_stat"]

                return hp, attack
            return None, None

    async def attack(self, enemy):
        if isinstance(enemy, Wizard):
            chance = random.randint(1, 5)
            if chance == 1:
                return f"@{enemy.pokemon_trainer} has parried your attack"
        if enemy.hp > self.power:
            enemy.hp -= self.power
            return f"Pertarungan @{self.pokemon_trainer} dengan @{enemy.pokemon_trainer}"
        else:
            enemy.hp = 0
            return f"@{self.pokemon_trainer} menang melawan @{enemy.pokemon_trainer}!"\
    
    async def feed2(self, feed_interval = 20, hp_increase = 10 ):
        current_time = datetime.now()  
        delta_time = timedelta(hours=feed_interval)  
        if (current_time - self.last_feed_time) > delta_time:
            self.hp += hp_increase
            self.last_feed_time = current_time
            return f"Kesehatan Pokemon dipulihkan. HP saat ini: {self.hp}"
        else:
            return f"Kalian dapat memberi makan Pokémon kalian di: {current_time-delta_time}"
                
    def feed(self):
        gained_exp = random.randint(15, 30)
        self.exp += gained_exp

        message = f"Your Pokémon ate some food and gained {gained_exp} EXP!\n"

    

        # Level up
        while self.exp >= 100:
            self.exp -= 100
            self.level += 1
            message += f"Congratulations! Your Pokémon reached Level {self.level}!\n"

        return message

    def train(self):
        gained_exp = random.randint(20, 50)
        self.exp += gained_exp

        message = f"Your Pokémon trained and gained {gained_exp} EXP!\n"

        while self.exp >= 100:
            self.exp -= 100
            self.level += 1
            message += f"Level Up! Your Pokémon is now Level {self.level}!\n"

class Wizard(Pokemon):
    async def attack(self, enemy):
        return await super().attack(enemy)
    
    async def feed2(self):
        return await super().feed2(feed_interval=1, hp_increase=20)
    
class Fighter(Pokemon):
    async def feed2(self):
        return await super().feed2(feed_interval=3,hp_increase=50)

    async def attack(self, enemy):
        if self.first_attack:
            damage = self.power
            self.first_attack = False
        else:
            bonus_damage = random.randint(1, 10)
            damage = self.power + bonus_damage

        if enemy.hp > damage:
            enemy.hp -= damage
            return f"@{self.pokemon_trainer} attacked @{enemy.pokemon_trainer} as much as {damage} damage!"
        else:
            enemy.hp = 0
            return f"@{self.pokemon_trainer} Has win against @{enemy.pokemon_trainer}!"

async def run():
    wizard = Wizard("username1")
    fighter = Fighter("username2")

    print(await wizard.info())
    print()
    print(await fighter.info())
    print()
    print(await fighter.attack(wizard))
if __name__ == '__main__':
    asyncio.run(run())