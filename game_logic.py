import random
from datetime import datetime
Players = {}
Factions = {}
day_start = datetime.time() 
    
class Player:
    def __init__(self, name, nation, territory, points, bank, is_in_faction, has_rolled = False):
        self.name = name
        self.nation = nation
        self.territory = territory
        self.points = points
        self.bank = bank
        self.is_in_faction = is_in_faction
        self.faction_name = None
        self.has_rolled = has_rolled
        Players[self.name] = vars(self)
    def point_roll(self, name):
        if self.has_rolled == True:
            print("You have already rolled!")
            return
        self.has_rolled = True
        # function for rolling 
        roll = random.randint(1, 10000)
        repeating_digits = 0
        print("Your roll was: "+ str(roll))
        points_before = self.points
        if roll >=1 and roll < 3000:
            self.points += 5
        if roll >= 3000 and roll < 6000:
            self.points += 10
        if roll >= 6000 and roll < 9000:
            self.points += 15
        if roll >= 9000 and roll < 10000:
            self.points += 20
        if roll == 10000:
            self.points += 50
        while roll % 10 == (roll // 10) % 10:
            repeating_digits += 1
            roll //= 10
        if repeating_digits >= 2:
            self.points += 10
        if repeating_digits >= 3:
            self.points += 20
        if repeating_digits >= 4:
            self.points += 50
        points_gained = self.points - points_before
        print("You have received "+str(points_gained)+" points")
    def bank_points(self, name,banked_points):
        if banked_points <= 0:
            print("invalid points amount")
            return
        if banked_points <= self.points:
            self.bank += banked_points
            self.points -= banked_points
            print("You now have "+str(self.bank)+" points in the bank and "+str(self.points)+" points on hand")
        else:
            print("not enough points to bank")
    def withdraw_points(self, name, withdraw_amount):
        if withdraw_amount <= 0:
            print("invalid withdraw amount")
            return
        if withdraw_amount <= self.bank:
            self.bank -= withdraw_amount
            self.points += withdraw_amount
            print("You now have "+str(self.bank)+" points in the bank and "+str(self.points)+" points on hand")
        else:
            print("not enough points in bank to withdraw")
    def info(self, name):
        print("Nation: "+self.nation)
        print("Territory: "+str(self.territory))
        print("Points: "+str(self.points))
        print("Bank: "+str(self.bank))
        faction = self.faction_name if (self.is_in_faction and self.faction_name) else "None"
        print("Faction: "+str(faction))
    def add_territory(self, name, new_territory):
        if new_territory <= 0:
            print("invalid territory amount")
            return
        if new_territory <= self.points:
            self.points -= new_territory
            self.territory += new_territory
            print("Claimed : "+str(new_territory)+" new territory.  You now have "+str(self.territory)+" territory and "+str(self.points)+" points on hand")
        else:
            print("not enough points to claim territories")
    def attack_territory(self, name, target_player, new_territory):
        if new_territory <= 0:
            print("invalid territory amount")
            return
        if target_player == self:
            print("cannot attack self")
            return
        if target_player.territory < new_territory:
            print("target does not have enough territory")
            return
        if new_territory <= self.points/2:
            self.points -= new_territory*2
            self.territory += new_territory
            target_player.territory -= new_territory
            print("Claimed : "+str(new_territory)+" new territory.  You now have "+str(self.territory)+" territory and "+str(self.points)+" points on hand")
            print("The target player now has "+str(target_player.territory)+" territory")
        else:
            print("not enough points to attack territories")
    def create_faction(self, name, faction_name):
        if self.is_in_faction == True:
            print("Already in faction!")
        else:
            player_faction = Faction(1, faction_name, 0)
            print("You have established "+faction_name)
            self.is_in_faction = True
            self.faction_name = faction_name

    def join_faction(self, name, faction_name):
        if self.is_in_faction == True:
            print("Already in faction!")
        else:
            if faction_name in Factions:
                Factions[faction_name]['faction_size'] += 1
            else:
                Faction(1, faction_name, 0)
            print("You have joined "+faction_name)
            self.is_in_faction = True
            self.faction_name = faction_name
    def leave_faction(self, name, faction_name):
        if self.is_in_faction == True:
            current_faction = getattr(self, 'faction_name', None)
            if current_faction is None or current_faction == faction_name:
                if faction_name in Factions:
                    Factions[faction_name]['faction_size'] -= 1
                print("Left "+faction_name)
                self.is_in_faction = False
                self.faction_name = None
            else:
                print("Not in this faction!")
        else:
            print("Not in faction!")
    def help(self):
        print("Commands:")
        print("roll - Roll for points")
        print("bank <amount> - Bank points")
        print("withdraw <amount> - Withdraw points from bank")
        print("info - Show player info")
        print("claim <amount> - Claim new territory")
        print("attack <target_player> <amount> - Attack another player's territory")
        print("create_faction <faction_name> - Create a new faction")
        print("join_faction <faction_name> - Join an existing faction")
        print("leave_faction <faction_name> - Leave your current faction")
    
    

class Faction:
    def __init__(self, faction_size, faction_name, faction_bank):
        self.faction_size = faction_size
        self.faction_name = faction_name
        self.faction_bank = faction_bank
        Factions[self.faction_name] = vars(self)

