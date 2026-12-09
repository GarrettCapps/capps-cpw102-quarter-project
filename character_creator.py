# Used for managing files
from pathlib import Path
# Used to support random choices
from random import randint
# Used to clear console for aesthetic reasons
from subprocess import run
from os import name
# Used for printing inventory and perk list at the end
# For aesthetic reasons
from textwrap import fill
# Used to ensure user can read randomly selected species and backgrounds
import time

# Initialize global variables for tracking character information like stats,
# skills, species/subspecies and background
# these are made global so that multiple functions can reference and modify them
# Rather than pass twenty variables back and forth
species = 0
background = 0
# Used by Vault Dweller background
side_effect = 0

# Hit dice are used to determine hit points
# And are spent by players in-game during short rests
# Both hit dice and hit points must be communicated
# to the user
hit_dice_count = 0
hit_dice = 0
hit_points = 0

# Radiation Resistance reduces rads taken by a percentage
# and is largely dependent on species
rad_resistance = 0

# Stats start at and have an absolute minimum of 1
# Though various bonuses raise it
strength = 1
perception = 1
endurance = 1
charisma = 1
intelligence = 1
agility = 1
luck = 1
# S.P.E.C.I.A.L. Stats can never go higher than 10
# (During character creation)
SPECIAL_MAXIMUM = 10

# Stat modifiers are derived from the formula of the Stat - 5
# Since all stats default to 1, all modifiers default to -4
strength_modifier = -4
perception_modifier = -4
endurance_modifier = -4
charisma_modifier = -4
intelligence_modifier = -4
agility_modifier = -4
luck_modifier = -4

# Tagged stats receive a bonus to saving throws, and need to be communicated to the user
strength_tagged = False
perception_tagged = False
endurance_tagged = False
charisma_tagged = False
intelligence_tagged = False
agility_tagged = False
luck_tagged = False

# Species give Stat bonuses which can not be removed
# effectively raising the stat floor above 1. These variables track those increases
strength_minimum = 1
perception_minimum = 1
endurance_minimum = 1
charisma_minimum = 1
intelligence_minimum = 1
agility_minimum = 1
luck_minimum = 1

# Skills range from 0 to 100 and, at character creation,
# are derives from their related S.P.E.C.I.A.L. stats

#Strength skills
melee = 0
#Perception skills
energy = 0
explosives = 0
lockpick = 0
#Endurance skills
big_guns = 0
survival = 0
unarmed = 0
#Charisma skills
barter = 0
speech = 0
#Intelligence skills
medicine = 0
repair = 0
science = 0
#Agility skills
small_guns = 0
sneak = 0
#Luck has no skills, instead giving all skills a small bonus

# Tagged skills receive a starting bonus of +15
# and have other minor gameplay implications
# and must be communicated to the user
melee_tagged = False
energy_tagged = False
explosives_tagged = False
lockpick_tagged = False
big_guns_tagged = False
survival_tagged = False
unarmed_tagged = False
barter_tagged = False
speech_tagged = False
medicine_tagged = False
repair_tagged = False
science_tagged = False
small_guns_tagged = False
sneak_tagged = False
# All characters get to choose one free tag skill
# except humans, which get three.
tags_left = 1
# Tagged skills gain a bonus of +15 to their starting rank
TAGGED_BONUS = 15


# (Most) Species give tagged skills. Tagged skills given by species can not be untagged
# and so their status being locked needs to be tracked
melee_locked = False
energy_locked = False
explosives_locked = False
lockpick_locked = False
big_guns_locked = False
survival_locked = False
unarmed_locked = False
barter_locked = False
speech_locked = False
medicine_locked = False
repair_locked = False
science_locked = False
small_guns_locked = False
sneak_locked = False

# SPECIAL points are spent by the user to increase their S.P.E.C.I.A.L. stats.
# Most species get 33 points. Humans get 35.
# Track remaining points to distribute
special_points = 33

# Used entirely for aesthetics
character_name = ""

def main():
    # use the global variables
    global species
    global background
    global special_points
    global tags_left
    global hit_points
    global melee
    global energy
    global explosives
    global lockpick
    global big_guns
    global survival
    global unarmed
    global barter
    global speech
    global medicine
    global repair
    global science
    global small_guns
    global sneak
    global character_name
    # input lists of species/subspecies and backgrounds
    # The user will select species and subspecies simultaneously
    # As I am unsure how I would associate them with each other with the modular approach I've taken
    with open("lists/species.txt", "r") as file:
        species_list = [line.strip() for line in file.readlines()]
    with open("lists/backgrounds.txt", "r") as file:
        backgrounds_list = [line.strip() for line in file.readlines()]
    # Prompt user to select species
    species = input_species_choice(species_list)
    # The Worker subspecies of Synths (synthetic humans) get a choice on
    # whether to tag Science or Barter.
    try:
        add_species_bonuses(species_list[species])
    except IndexError:
        add_homebrew_species_bonuses()
    # The list of perks printed at the end of character creation
    # Each species and background has its own list of perks
    # In a seperate file, allowing the list to be edited.
    perks_list = []
    try:
        species_file_path = Path(f"lists/perks/{species_list[species]}.txt")
    except IndexError:
        species_file_path = Path(f"lists/perks/homebrew_species.txt")
    if species_file_path.is_file() == True:
        # Species is not homebrew
        perks_list.extend(add_to_list("lists/perks/", species_list[species]))
    else:
        # Species is homebrew
        perks_list.extend(add_homebrew_perks("species"))
    # assign S.P.E.C.I.A.L. points to stats
    distribute_special()
    #Update S.P.E.C.I.A.L. modifiers now that S.P.E.C.I.A.L. has been distributed
    calculate_special_modifiers()
    # Prompt user to select a background
    background = input_background_choice(backgrounds_list)
    try:
        add_background_bonuses(backgrounds_list[background])
    except IndexError:
        add_homebrew_background_bonuses()
    # Backgrounds give one or more perks to characters
    try:
        background_perks_file_path = Path(f"lists/perks/{backgrounds_list[background]}.txt")
    except IndexError:
        background_perks_file_path = Path(f"lists/perks/homebrew_background.txt")
    if background_perks_file_path.is_file() == True:
        # Background is not homebrew (or is homebrew and has a file manually added)
        perks_list.extend(add_to_list("lists/perks/", backgrounds_list[background]))
    else:
        # Background is homebrew
        perks_list.extend(add_homebrew_perks("background"))
    # Backgrounds give characters their starting inventories
    inventory = []
    try:
        inventories_file_path = Path(f"lists/inventories/{backgrounds_list[background]}.txt")
    except IndexError:
        inventories_file_path = Path(f"lists/inventories/homebrew.txt")
    if inventories_file_path.is_file() == True:
        inventory.extend(add_to_list("lists/inventories", backgrounds_list[background]))
    else:
        # Homebrew backgrounds will be given a set caps (money) amount
        # Determined by the average from each background
        # Rather than inputting a list of items from the user that will
        # Have been generated by them spending caps anyways
        inventory.append("1295 caps*")
        # This amount would technically be decided by the Overseer (Game Master), hence the asterisk.
    # Selecting a tagged skill/ tagged skills
    distribute_skill_tags()
    # Calculate the ranks of all skills
    melee = calculate_skill(melee, melee_tagged, strength)
    energy = calculate_skill(energy, energy_tagged, perception)
    explosives = calculate_skill(explosives, explosives_tagged, perception)
    lockpick = calculate_skill(lockpick, lockpick_tagged, perception)
    big_guns = calculate_skill(big_guns, big_guns_tagged, endurance)
    survival = calculate_skill(survival, survival_tagged, endurance)
    unarmed = calculate_skill(unarmed, unarmed_tagged, endurance)
    barter = calculate_skill(barter, barter_tagged, charisma)
    speech = calculate_skill(speech, speech_tagged, charisma)
    medicine = calculate_skill(medicine, medicine_tagged, intelligence)
    repair = calculate_skill(repair, repair_tagged, intelligence)
    science = calculate_skill(science, science_tagged, intelligence)
    small_guns = calculate_skill(small_guns, small_guns_tagged, agility)
    sneak = calculate_skill(sneak, sneak_tagged, agility)
    # Calculate character's Hit Points
    hit_points = calculate_hit_points(hit_dice, endurance_modifier)
    character_name = input_character_name()
    # Final output
    print_header()
    print_character_sheet(species_list, backgrounds_list, perks_list, inventory)
    print_footer()

def print_header():
    # Clear console of previous inputs/outputs for aesthetic reasons
    # cls if on windows, clear for Mac and Linux
    run("cls" if name == "nt" else "clear", shell=True)
    # Header modeled after Fallout's in-game terminals
    print("=====================================================")
    print("WELCOME TO ROBCO INDUSTRIES [TM] Termlink. RobcOS 1.0")
    print("    Vaults and Vertibirds Character Creator Mk. I    ")
    print("=====================================================")

def print_footer():
    # Footer modeled after Fallout's in-game terminals
    print("=====================================================")
    print("      ROBCO INDUSTRIES UNIFIED OPERATING SYSTEM      ")
    print("        COPYRIGHT 2075-2077 ROBCO INDUSTRIES         ")
    print("=====================================================")
    # Credit the creators of V&V as they are credited in the W.S.G.
    print("               Vaults & Vertibirds by:               ")
    print("         u/ThunderMateria and u/Mike_R_Phone         ")
    print("=====================================================")
    print("                    POWERING DOWN                    ")
    print("                       Goodbye!                      ")
    print("=====================================================")

def confirm(confirmation_dialog="Are you sure?[Y/N]: "):
    # Loop to ensure valid input
    while True:
        confirmation = input(confirmation_dialog).strip().upper()
        if confirmation == "Y":
            return True
        elif confirmation == "N":
            return False
        else:
            # Invalid input. Inform user and ask again.
            print("Please enter a valid response!")

def input_species_choice(species_list):
    print_header()
    print("[-1]: Random")
    for i in range(len(species_list)):
            # Number each choice
            print(f"[{i}]: {species_list[i]}")
    print(f"[{len(species_list)}]: Homebrew")
    while True: #loop to ensure a valid input
        try:
            species_choice = int(input("Select a species: "))
        except ValueError: # prevent non-integer input
            print("Please enter an integer value!")
        else:
            #only return a valid value
            if species_choice <= len(species_list):
                # -1 indicates a random choice
                if species_choice == -1:
                    # Confirm the user intended to select random
                    print("You selected [-1]: Random.")
                    species_confirm = confirm()
                    if species_confirm == True:
                        species_choice = randint(0, len(species_list) - 1)
                        print(f"Selected [{species_choice}]: {species_list[species_choice]}")
                        time.sleep(1.5)
                        return species_choice
                elif species_choice == len(species_list):
                    # Homebrew Species not added to species file
                    print(f"You selected [{species_choice}]: Homebrew.")
                    species_confirm = confirm()
                    if species_confirm == True:
                        return species_choice
                elif species_choice < -1:
                    # Invalid choice
                    print("Please enter a valid choice!")
                else :
                    # Confirm the user selected the intended species
                    print(f"You selected [{species_choice}]: {species_list[species_choice]}.")
                    species_confirm = confirm()
                    if species_confirm == True:
                        return species_choice
            else:
                print("Please enter a valid choice!")

# Background choice operates functionally the same as species
# With the exception of text
def input_background_choice(backgrounds_list):
    print_header()
    print("[-1]: Random")
    for i in range(len(backgrounds_list)):
            # Number each choice
            print(f"[{i}]: {backgrounds_list[i]}")
    print(f"[{len(backgrounds_list)}]: Homebrew")
    while True: #loop to ensure a valid input
        try:
            background_choice = int(input("Select a background: "))
        except ValueError: # prevent non-integer input
            print("Please enter an integer value!")
        else:
            #only return a valid value
            if background_choice <= len(backgrounds_list):
                # -1 indicates a random choice
                if background_choice == -1:
                    # Confirm the user intended to select random
                    print("You selected [-1]: Random.")
                    background_confirm = confirm()
                    if background_confirm == True:
                        background_choice = randint(0, len(backgrounds_list) - 1)
                        print(f"Selected [{background_choice}]: {backgrounds_list[background_choice]}")
                        time.sleep(1.5)
                        return background_choice
                elif background_choice == len(backgrounds_list):
                    print(f"You selected [{background_choice}]: Homebrew.")
                    background_confirm = confirm()
                    if background_confirm == True:
                        return background_choice
                elif background_choice < -1:
                    # Invalid Choice
                    print("Please enter a valid choice!")
                else :
                    # Confirm the user selected the intended background
                    print(f"You selected [{background_choice}]: {backgrounds_list[background_choice]}.")
                    background_confirm = confirm()
                    if background_confirm == True:
                        return background_choice
            else:
                print("Please enter a valid choice!")

def add_species_bonuses(species_name):
    # Each species gives a S.P.E.C.I.A.L. stat bonus.
    # Most also give a tagged skill
    # Species also determines a character's hit dice
    # And their base speed

    # S.P.E.C.I.A.L. Stats
    global strength
    global perception
    global endurance
    global charisma
    global intelligence
    global agility
    global luck
    global special_points
    # S.P.E.C.I.A.L. Stat bonuses can not be removed
    global strength_minimum
    global perception_minimum
    global endurance_minimum
    global charisma_minimum
    global intelligence_minimum
    global agility_minimum
    global luck_minimum
    # Skills
    global melee_tagged
    global energy_tagged
    global explosives_tagged
    global lockpick_tagged
    global big_guns_tagged
    global survival_tagged
    global unarmed_tagged
    global barter_tagged
    global speech_tagged
    global medicine_tagged
    global repair_tagged
    global science_tagged
    global small_guns_tagged
    global sneak_tagged
    global tags_left
    # Skill tags added by subspecies can not be removed
    global melee_locked
    global energy_locked
    global explosives_locked
    global lockpick_locked
    global big_guns_locked
    global survival_locked
    global unarmed_locked
    global barter_locked
    global speech_locked
    global medicine_locked
    global repair_locked
    global science_locked
    global small_guns_locked
    global sneak_locked
    # Other stats affected by species
    global speed
    global hit_dice_count
    global hit_dice
    global rad_resistance
    match species_name:
        case "RobCo Assaultron":
            agility += 2
            speed = 35
            hit_dice_count = 1
            hit_dice = 8
            rad_resistance = 50

            endurance += 1
            
            sneak_tagged = True
            sneak_locked = True
        case "Gunner Assaultron":
            agility += 2
            speed = 35
            hit_dice_count = 1
            hit_dice = 8
            rad_resistance = 50

            perception += 1
            energy_tagged = True
            energy_locked = True
        case "Ghoul":
            endurance += 2
            speed = 35
            hit_dice_count = 1
            hit_dice = 6

            agility += 1
            sneak_tagged = True
            sneak_locked = True
        case "Glowing One Ghoul":
            endurance += 2
            speed = 35
            hit_dice_count = 1
            hit_dice = 6

            endurance += 1
            sneak_tagged = True
            sneak_locked = True
        case "Human":
            charisma += 2
            speed = 30
            hit_dice_count = 1
            hit_dice = 8

            # Humans get additional free tags
            # and S.P.E.C.I.A.L. points
            tags_left += 2
            special_points += 2
        case "Mr. Handy":
            intelligence += 2
            speed = 35
            hit_dice_count = 1
            hit_dice = 8
            rad_resistance = 50

            luck += 1
            repair_tagged = True
            repair_locked = True
        case "Mr. Gutsy":
            intelligence += 2
            speed = 35
            hit_dice_count = 1
            hit_dice = 8
            rad_resistance = 50

            endurance += 1
            energy_tagged = True
            energy_locked = True
        case "Miss Nanny":
            intelligence += 2
            speed = 35
            hit_dice_count = 1
            hit_dice = 8
            rad_resistance = 50

            charisma += 1
            medicine_tagged = True
            medicine_locked = True
        case "Protectron Fire Brigadier":
            endurance += 2
            speed = 25
            hit_dice_count = 1
            hit_dice = 12
            rad_resistance = 50

            endurance += 1
            unarmed_tagged = True
            unarmed_locked = True
        case "Medic Protectron":
            endurance += 2
            speed = 25
            hit_dice_count = 1
            hit_dice = 12
            rad_resistance = 50

            intelligence += 1
            medicine_tagged = True
            medicine_locked = True
        case "Police Protectron":
            endurance += 2
            speed = 25
            hit_dice_count = 1
            hit_dice = 12
            rad_resistance = 50

            perception += 1
            energy_tagged = True
            energy_locked = True
        case "Utility Protectron":
            endurance += 2
            speed = 25
            hit_dice_count = 1
            hit_dice = 12
            rad_resistance = 50

            strength += 1
            unarmed_tagged = True
            unarmed_locked = True
        case "Think Tank Robobrain":
            intelligence += 2
            speed = 30
            hit_dice_count = 1
            hit_dice = 10
            rad_resistance = 50

            luck += 1
            science_tagged = True
            science_locked = True
        case "Mariposa Robobrain":
            intelligence += 2
            speed = 25
            hit_dice_count = 1
            hit_dice = 10
            rad_resistance = 50

            strength += 1
            repair_tagged = True
            repair_locked = True
        case "RobCo Securitron":
            luck += 2
            speed = 35
            hit_dice_count = 1
            hit_dice = 10
            rad_resistance = 50

            endurance += 1
            science_tagged = True
            science_locked = True
        case "Independent Securitron":
            luck += 2
            speed = 35
            hit_dice_count = 1
            hit_dice = 10
            rad_resistance = 50

            charisma += 1
            barter_tagged = True
            barter_locked = True
        case "East Coast Super Mutant":
            strength += 2
            speed = 30
            hit_dice_count = 1
            hit_dice = 12
            rad_resistance = 100

            endurance += 1
            small_guns_tagged = True
            small_guns_locked = True
        case "West Coast Super Mutant":
            strength += 2
            speed = 30
            hit_dice_count = 1
            hit_dice = 12
            rad_resistance = 100

            intelligence += 1
            melee_tagged = True
            melee_locked = True
        case "Nightkin Super Mutant":
            strength += 2
            speed = 30
            hit_dice_count = 1
            hit_dice = 12
            rad_resistance = 100

            agility += 1
            sneak_tagged = True
            sneak_locked = True
        case "Gen. 2 Synth Strider":
            endurance += 1
            intelligence += 1
            speed = 30
            hit_dice_count = 1
            hit_dice = 6
            rad_resistance = 50

            perception += 1
            energy_tagged = True
            energy_locked = True
        case "Gen. 2 Synth Worker":
            endurance += 1
            intelligence += 1
            speed = 30
            hit_dice_count = 1
            hit_dice = 6
            rad_resistance = 50

            # Worker synths get to choose to tag either Science or Barter
            worker_synth_tag_select(species_name)
        case "Gen. 3 Synth Strider":
            perception += 2
            speed = 30
            hit_dice_count = 1
            hit_dice = 8

            perception += 1
            energy_tagged = True
            energy_locked = True
        case "Gen. 3 Synth Worker":
            perception += 2
            speed = 30
            hit_dice_count = 1
            hit_dice = 8

            charisma += 1
            worker_synth_tag_select(species_name)
        case _:
            # Homebrew species handling
            add_homebrew_species_bonuses()
    # Update S.P.E.C.I.A.L. Stat minimums
    strength_minimum = strength
    perception_minimum = perception
    endurance_minimum = endurance
    charisma_minimum = charisma
    intelligence_minimum = intelligence
    agility_minimum = agility
    luck_minimum = luck

def add_homebrew_species_bonuses():
    # S.P.E.C.I.A.L. Stats
    global strength
    global perception
    global endurance
    global charisma
    global intelligence
    global agility
    global luck
    # S.P.E.C.I.A.L. Stat bonuses can not be removed
    global strength_minimum
    global perception_minimum
    global endurance_minimum
    global charisma_minimum
    global intelligence_minimum
    global agility_minimum
    global luck_minimum
    # Skills
    global tags_left
    # Other stats affected by species
    global speed
    global hit_dice_count
    global hit_dice
    global rad_resistance
    print_header()
    print("Homebrew species detected!")
    # S.P.E.C.I.A.L. Stat bonus(es)
    while True:
        # Loop to support multiple bonuses
        print("[0]: Strength")
        print("[1]: Perception")
        print("[2]: Endurance")
        print("[3]: Charisma")
        print("[4]: Intelligence")
        print("[5]: Agility")
        print("[6]: Luck")
        print("[7]: Finish")
        while True:
            # Loop for confirming intended input
            while True:
                # Loop for ensuring valid input
                stat_to_modify = input("Enter a S.P.E.C.I.A.L. stat to give a bonus to or [7] to finish: ")
                # Verify input is an integer
                try:
                    stat_to_modify = int(stat_to_modify)
                except ValueError:
                    print("Please enter an integer value!")
                else:
                    # Verify that input is a valid stat
                    if stat_to_modify >= 0 and stat_to_modify <= 7:
                        break
                    else:
                        print("Please enter a valid stat!")
            if stat_to_modify != 7:
                while True:
                    # Loop for ensuring valid input
                    amount_to_modify = input("Is the bonus [1] or [2]? ")
                    # Verify that input is an integer
                    try:
                        amount_to_modify = int(amount_to_modify)
                    except ValueError:
                        print("Please enter an integer value!")
                    else:
                        # Verify that input is a valid amount
                        if amount_to_modify == 1 or amount_to_modify == 2:
                            break
                        else:
                            print("Please enter a valid bonus!")
            homebrew_confirm = confirm()
            if homebrew_confirm == True:
                break
        match stat_to_modify:
            case 0:
                #Strength
                if strength + amount_to_modify <= SPECIAL_MAXIMUM:
                    # Adding
                    strength += amount_to_modify
                    strength_minimum += amount_to_modify
                else:
                    # Adding too much
                    strength = SPECIAL_MAXIMUM
                    strength_minimum = SPECIAL_MAXIMUM
            case 1:
                # Perception
                if perception + amount_to_modify <= SPECIAL_MAXIMUM:
                    # Adding
                    perception += amount_to_modify
                    perception_minimum += amount_to_modify
                else:
                    # Adding too much
                    perception = SPECIAL_MAXIMUM
                    perception_minimum = SPECIAL_MAXIMUM
            case 2:
                # Endurance
                if endurance + amount_to_modify <= SPECIAL_MAXIMUM:
                    # Adding
                    endurance += amount_to_modify
                    endurance_minimum += amount_to_modify
                else:
                    # Adding too much
                    endurance = SPECIAL_MAXIMUM
                    endurance_minimum = SPECIAL_MAXIMUM
            case 3:
                # Charisma
                if charisma + amount_to_modify <= SPECIAL_MAXIMUM:
                    # Adding
                    charisma += amount_to_modify
                    charisma_minimum += amount_to_modify
                else:
                    # Adding too much
                    charisma = SPECIAL_MAXIMUM
                    charisma_minimum = SPECIAL_MAXIMUM
            case 4:
                # Intelligence
                if intelligence + amount_to_modify <= SPECIAL_MAXIMUM:
                    # Adding
                    intelligence += amount_to_modify
                    intelligence_minimum += amount_to_modify
                else:
                    # Adding too much
                    intelligence = SPECIAL_MAXIMUM
                    intelligence_minimum = SPECIAL_MAXIMUM
            case 5:
                # Agility
                if agility + amount_to_modify <= SPECIAL_MAXIMUM:
                    # Adding
                    agility += amount_to_modify
                    agility_minimum += amount_to_modify
                else:
                    # Adding too much
                    agility = SPECIAL_MAXIMUM
                    agility_minimum = SPECIAL_MAXIMUM
            case 6:
                # Luck
                if luck + amount_to_modify <= SPECIAL_MAXIMUM:
                    # Adding
                    luck += amount_to_modify
                    luck_minimum += amount_to_modify
                else:
                    # Adding too much
                    luck = SPECIAL_MAXIMUM
                    luck_minimum = SPECIAL_MAXIMUM
            case 7:
                # No (more) bonuses
                break
    # Rather than ask the user now, simply give them
    # an extra free tag for their species
    tags_left += 1
    # Input speed
    while True:
        # Loop to confirm intended input
        while True:
            # Loop to confirm valid input
            speed_input = input("Please enter your species' base Speed in feet: ")
            # Verify input is an integer
            try:
                speed_input = int(speed_input)
            except ValueError:
                print("Please enter an integer value!")
            else:
                # Verify input is valid
                if speed_input > 0:
                    # V&V, like most D&D-derived systems, uses five foot square grids for combat
                    if(speed_input % 5 == 0):
                        break
                    else:
                        print("Speed must be divisible by 5!")
                else:
                    print("Speed must be positive!")
        homebrew_confirm = confirm(f"You entered {speed_input}. Are you sure?[Y/N] ")
        if homebrew_confirm == True:
            break
    speed = speed_input
    # Input hit dice and hit dice count
    # All species use 1, but supporting a hypothetical species with multiple
    # takes little effort and prevents issues should such a species be used.
    while True:
        while True:
            hit_dice_count_input = input("Please enter your species' Hit Dice count: ")
            try:
                hit_dice_count_input = int(hit_dice_count_input)
            except ValueError:
                print("Please enter an integer value!")
            else:
                if hit_dice_count_input >= 1:
                    break
                else:
                    print("Hit Dice count must be greater than or equal to 1!")
        # Input Hit Dice type
        while True:
            hit_dice_input = input("Please enter your species' Hit Dice type: ")
            try:
                hit_dice_input = int(hit_dice_input)
            except ValueError:
                print("Please enter an integer value!")
            else:
                # Must use a valid type of dice.
                # 100 is extremely unlikely, but d100s are used in the system
                # and adding support for it does no harm
                if hit_dice_input in [4,6,8,10,12,20,100]:
                    break
                else:
                    print("Hit Dice must be a valid type of dice (4, 6, 8, 10, 12, 20, 100)!")
        
        homebrew_confirm = confirm(f"You entered {hit_dice_count_input}d{hit_dice_input}. Are you sure?[Y/N] ")
        if homebrew_confirm == True:
            break
    hit_dice_count = hit_dice_count_input
    hit_dice = hit_dice_input
    # Input Rad resistance
    while True:
        while True:
            rad_resistance_input = input("Please enter your species' Rad Resistance: ")
            try:
                rad_resistance_input = int(rad_resistance_input)
            except ValueError:
                print("Please enter an integer value!")
            else:
                # Must use a valid type of dice.
                # 100 is extremely unlikely, but d100s are used in the system
                # and adding support for it does no harm
                if rad_resistance_input >= 0 and rad_resistance_input <= 100:
                    break
                else:
                    print("Rad resistance must be between 0 and 100!")
        homebrew_confirm = confirm(f"You entered {rad_resistance_input}%. Are you sure?[Y/N] ")
        if homebrew_confirm == True:
            break
    rad_resistance = rad_resistance_input
   
def add_background_bonuses(background_name):
    # Each background gives one tag skill and two tag stats
    # More or less unique to that background.
    # Using global tagged varaibles
    # S.P.E.C.I.A.L. Stats
    global strength_tagged
    global perception_tagged
    global endurance_tagged
    global charisma_tagged
    global intelligence_tagged
    global agility_tagged
    global luck_tagged
    # Skills
    global melee_tagged
    global energy_tagged
    global explosives_tagged
    global lockpick_tagged
    global big_guns_tagged
    global survival_tagged
    global unarmed_tagged
    global barter_tagged
    global speech_tagged
    global medicine_tagged
    global repair_tagged
    global science_tagged
    global small_guns_tagged
    global sneak_tagged
    # Skill tags added by subspecies can not be removed
    global melee_locked
    global energy_locked
    global explosives_locked
    global lockpick_locked
    global big_guns_locked
    global survival_locked
    global unarmed_locked
    global barter_locked
    global speech_locked
    global medicine_locked
    global repair_locked
    global science_locked
    global small_guns_locked
    global sneak_locked
    # Used by Vault Dweller background
    global side_effect
    # Allows for extra tags if a background and species overlap
    global tags_left

    match background_name:
        case "Addict":
            if melee_tagged == False:
                melee_tagged = True
                melee_locked = True
            else:
                # If a background and species share a tagged skill,
                # The user gets an extra free tag
                tags_left += 1

            endurance_tagged = True
            luck_tagged = True
        case "City Dweller":
            if speech_tagged == False:
                speech_tagged = True
                speech_locked = True
            else:
                tags_left += 1
            
            charisma_tagged = True
            intelligence_tagged = True
        case "Doctor":
            if medicine_tagged == False:
                medicine_tagged = True
                medicine_locked = True
            else:
                tags_left += 1
            
            endurance_tagged = True
            intelligence_tagged = True
        case "Farmer":
            if survival_tagged == False:
                survival_tagged = True
                survival_locked = True
            else:
                tags_left += 1
            
            endurance_tagged = True
            charisma_tagged = True
        case "Follower":
            if speech_tagged == False:
                speech_tagged = True
                speech_locked = True
            else:
                tags_left += 1
            
            endurance_tagged = True
            luck_tagged = True
        case "Gang Member":
            if small_guns_tagged == False:
                small_guns_tagged = True
                small_guns_locked = True
            else:
                tags_left += 1
            
            charisma_tagged = True
            agility_tagged = True
        case "Greaser":
            if unarmed_tagged == False:
                unarmed_tagged = True
                unarmed_locked = True
            else:
                tags_left += 1
            
            strength_tagged = True
            charisma_tagged = True
        case "Hunter":
            if small_guns_tagged == False:
                small_guns_tagged = True
                small_guns_locked = True
            else:
                tags_left += 1
            
            perception_tagged = True
            agility_tagged = True
        case "Infiltrator":
            if speech_tagged == False:
                speech_tagged = True
                speech_locked = True
            else:
                tags_left += 1
            
            charisma_tagged = True
            luck_tagged = True
        case "Investigator":
            if speech_tagged == False:
                speech_tagged = True
                speech_locked = True
            else:
                tags_left += 1
            
            perception_tagged = True
            intelligence_tagged = True
        case "Mechanic":
            if repair_tagged ==  False:
                repair_tagged = True
                repair_locked = True
            else:
                tags_left += 1
            
            strength_tagged = True
            intelligence_tagged = True
        case "Mercenary":
            if small_guns_tagged == False:
                small_guns_tagged = True
                small_guns_locked = True
            else:
                tags_left += 1
            
            strength_tagged = True
            endurance_tagged = True
        case "Merchant":
            if barter_tagged == False:
                barter_tagged = True
                barter_locked = True
            else:
                tags_left += 1
            
            charisma_tagged = True
            luck_tagged = True
        case "Raider":
            if explosives_tagged == False:
                explosives_tagged = True
                explosives_locked = True
            else:
                tags_left += 1
            
            endurance_tagged = True
            agility_tagged = True
        case "Scavver":
            if barter_tagged == False:
                barter_tagged = True
                barter_locked = True
            else:
                tags_left += 1
            
            strength_tagged = True
            luck_tagged = True
        case "Scientist":
            if science_tagged == False:
                science_tagged = True
                science_locked = True
            else:
                tags_left += 1
            
            intelligence_tagged = True
            luck_tagged = True
        case "Settler":
            if survival_tagged == False:
                survival_tagged = True
                survival_locked = True
            else:
                tags_left += 1
            
            endurance_tagged = True
            intelligence_tagged = True
        case "Soldier":
            if energy_tagged == False:
                energy_tagged = True
                energy_locked = True
            else:
                tags_left += 1
            
            strength_tagged = True
            perception_tagged = True
        case "Thief":
            if lockpick_tagged == False:
                lockpick_tagged = True
                lockpick_locked = True
            else:
                tags_left += 1
            
            perception_tagged = True
            agility_tagged = True
        case "Tribal":
            if survival_tagged == False:
                survival_tagged = True
                survival_locked = True
            else:
                tags_left += 1
            
            perception_tagged = True
            endurance_tagged = True
        case "Vault Dweller":
            if speech_tagged == False:
                speech_tagged = True
                speech_locked = True
            else:
                tags_left += 1
            
            charisma_tagged = True
            intelligence_tagged = True
            # Vault Dwellers get a random side effect as part of their perk
            side_effect = generate_vault_dweller_side_effect()
        case "War Survivor":
            if sneak_tagged == False:
                sneak_tagged = True
                sneak_locked = True
            else:
                tags_left += 1
            
            agility_tagged = True
            luck_tagged = True
        case _:
            # Homebrew Background Handling
            add_homebrew_background_bonuses()

def add_homebrew_background_bonuses():
    # S.P.E.C.I.A.L. Stats tagged variables
    global strength_tagged
    global perception_tagged
    global endurance_tagged
    global charisma_tagged
    global intelligence_tagged
    global agility_tagged
    global luck_tagged
    # Skills
    global tags_left
    
    print_header()
    print("Homebrew background detected!")
    print("[0]: Strength")
    print("[1]: Perception")
    print("[2]: Endurance")
    print("[3]: Charisma")
    print("[4]: Intelligence")
    print("[5]: Agility")
    print("[6]: Luck")
    # Each background gives two tagged S.P.E.C.I.A.L. stats
    stat_tags = 2
    while stat_tags != 0:
        while True:
            print("Tagged S.P.E.C.I.A.L. Stats recieve a bonus on saving throws.")
            special_tag_input = input(f"What is tagged S.P.E.C.I.A.L. Stat #{3 - stat_tags}? ")
            try:
                special_tag_input = int(special_tag_input)
            except ValueError:
                print("Please input an integer value!")
            else:
                if(special_tag_input >=0 and special_tag_input <= 6):
                    homebrew_confirm = confirm()
                    if homebrew_confirm == True:
                        break
                else:
                    print("Please select a valid stat!")
        match special_tag_input:
            case 0:
                # Strength
                if strength_tagged == False:
                    strength_tagged = True
                    stat_tags -= 1
            case 1:
                # Perception
                if perception_tagged == False:
                    perception_tagged = True
                    stat_tags -= 1
            case 2:
                # Endurance
                if endurance_tagged == False:
                    endurance_tagged = True
                    stat_tags -= 1
            case 3:
                # Charisma
                if charisma_tagged == False:
                    charisma_tagged = True
                    stat_tags -= 1
            case 4:
                # Intelligence
                if intelligence_tagged == False:
                    intelligence_tagged = True
                    stat_tags -= 1
            case 5:
                # Agility
                if agility_tagged == False:
                    agility_tagged = True
                    stat_tags -= 1
            case 6:
                # Luck
                if luck_tagged == False:
                    luck_tagged = True
                    stat_tags -= 1
    # As with homebrew races, rather than inputting a background tag skill
    # From the user, instead give them an additional tag skill
    tags_left += 1
        
def add_to_list(file_path, filename):
    # Opens file for species's or background's perk(s)
    # Or background's inventory before returning the
    # loaded perks/ items
    with open(f"{file_path}/{filename}.txt", "r") as file:
        created_list = [line.strip() for line in file.readlines()]
    return created_list

def add_homebrew_perks(species_or_class):
    perks_list = []
    while True:
        next_perk = input(f"Enter the next perk for your {species_or_class}. Enter [STOP] to finish: ")
        if next_perk.strip().upper() != "STOP":
            perk_confirm = confirm(f"You entered {next_perk}. Is that correct?[Y/N] ")
            if perk_confirm == True:
                perks_list.append(next_perk)
        elif next_perk.strip().upper() == "STOP":
            return perks_list
                
def worker_synth_tag_select(species_name):
    # Worker Synths have to select between two tagged skill bonuses: Barter or Science
    global barter_tagged
    global barter_locked
    global science_tagged
    global science_locked
    print(f"{species_name} requires you to choose between two tag skills.")
    print("[0]: Barter")
    print("[1]: Science")
    while True: #loop to ensure a valid input
        try:
            synth_tag_choice = int(input("Select a skill to tag: "))
        except ValueError: # prevent non-integer input
            print("Please enter an integer value!")
        else:
            if synth_tag_choice == 0 or synth_tag_choice == 1:
                # Confirm the user selected the intended background
                print(f"You selected [{synth_tag_choice}]: ", end="")
                if synth_tag_choice == 0:
                    print("Barter.")
                else:
                    print("Science.")
                synth_tag_confirm = confirm()
                if synth_tag_confirm == True:
                    if synth_tag_choice == 0:
                        barter_tagged = True
                        barter_locked = True
                        break
                    else:
                        science_tagged = True
                        science_locked = False
                        break
            else:
                print("Please enter a valid choice!")

def generate_vault_dweller_side_effect():
    # Populate side effects list from file
    with open("lists/side_effects.txt", "r") as file:
            side_effects_list = [line.strip() for line in file.readlines()]
    print("Vault Dwellers have a random side effect from")
    print("their Vault and its experiment. You rolled:")
    # Randomly select side effect
    random_side_effect = randint(0, len(side_effects_list))
    # Print to user
    print(f"[{random_side_effect}]: {side_effects_list[random_side_effect]}")
    # Save for printing at the end
    return random_side_effect

def modify_special(stat, stat_minimum, stat_maximum, stat_change, special_points):
    # Ensure that the stat remains within its bounds
    if stat + stat_change >= stat_minimum:
        if stat_change < 0:
            # Subtracting
            stat += stat_change
            special_points -= stat_change
        elif stat + stat_change <= stat_maximum:
            # Adding
            if stat_change <= special_points:
                stat += stat_change
                special_points -= stat_change
            else:
                # Not enough S.P.E.C.I.A.L. Points
                stat += special_points
                special_points = 0
        else:
            #Adding too much
            if special_points >= stat_maximum - stat:
                special_points -= (stat_maximum - stat)
                stat = stat_maximum
            else:
                # Not enough S.P.E.C.I.A.L. Points
                stat += special_points
                special_points = 0
    else:
        #subtracting too much
        special_points += (stat - stat_minimum)
        stat = stat_minimum
    return stat, special_points

def distribute_special():
    # Use global S.P.E.C.I.A.L. stat variables
    global strength
    global perception
    global endurance
    global charisma
    global intelligence
    global agility
    global luck
    global special_points
    while True:
        if strength + perception + endurance + charisma + intelligence + agility + luck == 70:
            # If all S.P.E.C.I.A.L. stats are 10, end the loop early
            special_points = 0
            break
        print_header()
        print(f"[0]: Strength: {strength}")
        print(f"[1]: Perception: {perception}")
        print(f"[2]: Endurance: {endurance}")
        print(f"[3]: Charisma: {charisma}")
        print(f"[4]: Intelligence: {intelligence}")
        print(f"[5]: Agility: {agility}")
        print(f"[6]: Luck: {luck}")
        print(f"S.P.E.C.I.A.L. Points remaining: {special_points}")
        while True:
            stat = input("Select a S.P.E.C.I.A.L. stat to modify: ")
            try:
                stat = int(stat)
            except ValueError:
                print("Please enter a valid stat!")
            else:
                if stat >= 0 and stat <= 6:
                    break
        match stat:
            case 0:
                # Strength
                print("Modifying Strength.")
                stat_change = input("Enter amount to modify by: ")
                try:
                    stat_change = int(stat_change)
                except ValueError:
                    print("Please enter an integer value!")
                else:
                    strength, special_points = modify_special(strength, strength_minimum, SPECIAL_MAXIMUM, stat_change, special_points)
            case 1:
                # Perception
                print("Modifying Perception.")
                stat_change = input("Enter amount to modify by: ")
                try:
                    stat_change = int(stat_change)
                except ValueError:
                    print("Please enter an integer value!")
                else:
                    perception, special_points = modify_special(perception, perception_minimum, SPECIAL_MAXIMUM, stat_change, special_points)
            case 2:
                # Endurance
                print("Modifying Endurance.")
                stat_change = input("Enter amount to modify by: ")
                try:
                    stat_change = int(stat_change)
                except ValueError:
                    print("Please enter an integer value!")
                else:
                    endurance, special_points = modify_special(endurance, endurance_minimum, SPECIAL_MAXIMUM, stat_change, special_points)
            case 3:
                # Charisma
                print("Modifying Charisma.")
                stat_change = input("Enter amount to modify by: ")
                try:
                    stat_change = int(stat_change)
                except ValueError:
                    print("Please enter an integer value!")
                else:
                   charisma, special_points = modify_special(charisma, charisma_minimum, SPECIAL_MAXIMUM, stat_change, special_points)
            case 4:
                # Intelligence
                print("Modifying Intelligence.")
                stat_change = input("Enter amount to modify by: ")
                try:
                    stat_change = int(stat_change)
                except ValueError:
                    print("Please enter an integer value!")
                else:
                    intelligence, special_points = modify_special(intelligence, intelligence_minimum, SPECIAL_MAXIMUM, stat_change, special_points)
            case 5:
                # Agility
                print("Modifying Agility.")
                stat_change = input("Enter amount to modify by: ")
                try:
                    stat_change = int(stat_change)
                except ValueError:
                    print("Please enter an integer value!")
                else:
                    agility, special_points = modify_special(agility, agility_minimum, SPECIAL_MAXIMUM, stat_change, special_points)
            case 6:
                # Luck
                print("Modifying Luck.")
                stat_change = input("Enter amount to modify by: ")
                try:
                    stat_change = int(stat_change)
                except ValueError:
                    print("Please enter an integer value!")
                else:
                    luck, special_points = modify_special(luck, luck_minimum, SPECIAL_MAXIMUM, stat_change, special_points)
            case _:
                print("Invalid Stat for Match Statement!")
                print("Breaking to end loop!")
                return
        if special_points == 0:
            print_header()
            print(f"[1]: Strength: {strength}")
            print(f"[2]: Perception: {perception}")
            print(f"[3]: Endurance: {endurance}")
            print(f"[4]: Charisma: {charisma}")
            print(f"[5]: Intelligence: {intelligence}")
            print(f"[6]: Agility: {agility}")
            print(f"[7]: Luck: {luck}")
            print(f"S.P.E.C.I.A.L. Points remaining: {special_points}")
            while True:
                stat_confirm = confirm("Confirm stats? [Y/N]: ")
                if stat_confirm == True:
                    #Confirmed
                    return
                elif stat_confirm == False:
                    # Unconfirmed
                    # Reset S.P.E.C.I.A.L.
                    break

def calculate_special_modifiers():
    global strength_modifier
    global perception_modifier
    global endurance_modifier
    global charisma_modifier
    global intelligence_modifier
    global agility_modifier
    global luck_modifier
    # Formula for calculating stat modifiers
    # Is the stat - 5
    strength_modifier = strength - 5
    perception_modifier = perception - 5
    endurance_modifier = endurance - 5
    charisma_modifier = charisma - 5
    intelligence_modifier = intelligence - 5
    agility_modifier = agility - 5
    luck_modifier = luck - 5

def calculate_hit_points(hit_dice, endurance_modifier):
    # Starting HP for characters is the maxmimum roll of their
    # Hit Die plus their endurance modifier
    hit_points = hit_dice + endurance_modifier
    return hit_points

def tagged_or_not(tagged):
    # Used when printing skills and stats to the console
    # Tagged skills and stats are marked with [*],
    # Untagged skills/ stats are marked with [ ].
    if tagged == True:
        return(f"[*]")
    elif tagged == False:
        return(f"[ ]")

def toggle_tag_skill(skill_tagged, skill_locked, skill_name, tags_left):
    if skill_locked == False:
        if skill_tagged == True:
            skill_tagged = False
            tags_left += 1
        else:
            skill_tagged = True
            tags_left -= 1
    else:
        print(f"{skill_name} is tagged by your species or background, and can not be changed!")
    return skill_tagged, tags_left

def distribute_skill_tags():
    global melee_tagged
    global energy_tagged
    global explosives_tagged
    global lockpick_tagged
    global big_guns_tagged
    global survival_tagged
    global unarmed_tagged
    global barter_tagged
    global speech_tagged
    global medicine_tagged
    global repair_tagged
    global science_tagged
    global small_guns_tagged
    global sneak_tagged
    global tags_left
    while True:
        # Prevent infinite loop if all skills are (somehow) tagged
        skill_tags = [melee_tagged,energy_tagged, explosives_tagged, lockpick_tagged, big_guns_tagged, survival_tagged, 
                  unarmed_tagged, barter_tagged, speech_tagged, medicine_tagged, repair_tagged, science_tagged, 
                  small_guns_tagged, sneak_tagged ]
        if all(skill_tags) == True and tags_left >= 1:
                break
        print_header()
        print(f"[0]: {tagged_or_not(melee_tagged)} Melee Weapons")
        print(f"[1]: {tagged_or_not(energy_tagged)} Energy Weapons")
        print(f"[2]: {tagged_or_not(explosives_tagged)} Explosives")
        print(f"[3]: {tagged_or_not(lockpick_tagged)} Lockpick")
        print(f"[4]: {tagged_or_not(big_guns_tagged)} Big Guns")
        print(f"[5]: {tagged_or_not(survival_tagged)} Survival")
        print(f"[6]: {tagged_or_not(unarmed_tagged)} Unarmed")
        print(f"[7]: {tagged_or_not(barter_tagged)} Barter")
        print(f"[8]: {tagged_or_not(speech_tagged)} Speech")
        print(f"[9]: {tagged_or_not(medicine_tagged)} Medicine")
        print(f"[10]: {tagged_or_not(repair_tagged)} Repair")
        print(f"[11]: {tagged_or_not(science_tagged)} Science")
        print(f"[12]: {tagged_or_not(small_guns_tagged)} Small Guns")
        print(f"[13]: {tagged_or_not(sneak_tagged)} Sneak")
        print("Tagged skills recieve a bonus")
        print("to their starting rank")
        print(f"Skill Tags remaining: {tags_left}.")
        tag_skill_choice = input("Select a skill to toggle tagged status: ")
        try:
            tag_skill_choice = int(tag_skill_choice)
        except ValueError:
            print("Please enter an integer value!")
        else:
            if tag_skill_choice > 0 or tag_skill_choice < 13:
                match tag_skill_choice:
                    case 0:
                        # Melee Weapons
                        melee_tagged, tags_left = toggle_tag_skill(melee_tagged, melee_locked, "Melee Weapons", tags_left)
                    case 1:
                        # Energy Weapons
                        energy_tagged, tags_left = toggle_tag_skill(energy_tagged, energy_locked, "Energy Weapons", tags_left)
                    case 2:
                        # Explosives
                        explosives_tagged, tags_left = toggle_tag_skill(explosives_tagged, explosives_locked, "Explosives", tags_left)
                    case 3:
                        # Lockpick
                        lockpick_tagged, tags_left = toggle_tag_skill(lockpick_tagged, lockpick_locked, "Lockpick", tags_left)
                    case 4:
                        # Big Guns
                        big_guns_tagged, tags_left = toggle_tag_skill(big_guns_tagged, big_guns_locked, "Big Guns", tags_left)
                    case 5:
                        # Survival
                        survival_tagged, tags_left = toggle_tag_skill(survival_tagged, survival_locked, "Survival", tags_left)
                    case 6:
                        # Unarmed
                        unarmed_tagged, tags_left = toggle_tag_skill(unarmed_tagged, unarmed_locked, "Unarmed", tags_left)
                    case 7:
                        # Barter
                        barter_tagged, tags_left = toggle_tag_skill(barter_tagged, barter_locked, "Barter", tags_left)
                    case 8:
                        # Speech
                        speech_tagged, tags_left = toggle_tag_skill(speech_tagged, speech_locked, "Speech", tags_left)
                    case 9:
                        # Medicine
                        medicine_tagged, tags_left = toggle_tag_skill(medicine_tagged, medicine_locked, "Medicine", tags_left)
                    case 10:
                        # Repair
                        repair_tagged, tags_left = toggle_tag_skill(repair_tagged, repair_locked, "Repair", tags_left)
                    case 11:
                        # Science
                        science_tagged, tags_left = toggle_tag_skill(science_tagged, science_locked, "Science", tags_left)
                    case 12:
                        # Small Guns
                        small_guns_tagged, tags_left = toggle_tag_skill(small_guns_tagged, small_guns_locked, "Small Guns", tags_left)
                    case 13:
                        # Sneak
                        sneak_tagged, tags_left = toggle_tag_skill(sneak_tagged, sneak_locked, "Sneak", tags_left)
        if tags_left == 0:
            print_header()
            print(f"[0]: {tagged_or_not(melee_tagged)} Melee Weapons")
            print(f"[1]: {tagged_or_not(energy_tagged)} Energy Weapons")
            print(f"[2]: {tagged_or_not(explosives_tagged)} Explosives")
            print(f"[3]: {tagged_or_not(lockpick_tagged)} Lockpick")
            print(f"[4]: {tagged_or_not(big_guns_tagged)} Big Guns")
            print(f"[5]: {tagged_or_not(survival_tagged)} Survival")
            print(f"[6]: {tagged_or_not(unarmed_tagged)} Unarmed")
            print(f"[7]: {tagged_or_not(barter_tagged)} Barter")
            print(f"[8]: {tagged_or_not(speech_tagged)} Speech")
            print(f"[9]: {tagged_or_not(medicine_tagged)} Medicine")
            print(f"[10]: {tagged_or_not(repair_tagged)} Repair")
            print(f"[11]: {tagged_or_not(science_tagged)} Science")
            print(f"[12]: {tagged_or_not(small_guns_tagged)} Small Guns")
            print(f"[13]: {tagged_or_not(sneak_tagged)} Sneak")
            print(f"Skill Tags remaining: {tags_left}.")
            while True:
                tags_confirm = confirm("Confirm tagged skills? [Y/N]: ")
                if tags_confirm == True:
                    return
                elif tags_confirm == False:
                    break

def calculate_skill(skill, skill_tagged, related_stat):
    # Base skill rank calculation
    skill = 2 * related_stat
    # Luck gives a small bonus to starting skill rank
    skill += luck
    # Tagged skills get a bonus of +15 to their starting rank
    if skill_tagged == True:
        skill += TAGGED_BONUS
    return skill

def input_character_name():
    while True:
        character_name = input("Name your character: ")
        name_confirm = confirm(f"You entered {character_name}. Are you sure?[Y/N]: ")
        if name_confirm == True:
            return character_name

def print_character_sheet(species_list, backgrounds_list, perks_list, inventory):
    print(fill(f"Character Name: {character_name}", width=53))
    try:
        print(f"Species: {species_list[species]}")
    except IndexError:
        print("Species: Homebrew")
    try:
        print(f"Background: {backgrounds_list[background]}")
    except IndexError:
        print("Background: Homebrew")
    print("")
    print("S.P.E.C.I.A.L. STATS:")
    print(f"{tagged_or_not(strength_tagged)} Strength: {strength}")
    print(f"Strength Modifier: {strength_modifier}")
    print(f"{tagged_or_not(perception_tagged)} Perception: {perception}")
    print(f"Perception Modifier: {perception_modifier}")
    print(f"{tagged_or_not(endurance_tagged)} Endurance: {endurance}")
    print(f"Endurance Modifier: {endurance_modifier}")
    print(f"{tagged_or_not(charisma_tagged)} Charisma: {charisma}")
    print(f"Charisma Modifier: {charisma_modifier}")
    print(f"{tagged_or_not(intelligence_tagged)} Intelligence: {intelligence}")
    print(f"Intelligence Modifier: {intelligence_modifier}")
    print(f"{tagged_or_not(agility_tagged)} Agility: {agility}")
    print(f"Agility Modifier: {agility_modifier}")
    print(f"{tagged_or_not(luck_tagged)} Luck: {luck}")
    print(f"Luck Modifier: {luck_modifier}")
    print("")
    print("SKILLS:")
    print(f"{tagged_or_not(melee_tagged)} Melee Weapons: {melee}")
    print(f"{tagged_or_not(energy_tagged)} Energy Weapons: {energy}")
    print(f"{tagged_or_not(explosives_tagged)} Explosives: {explosives}")
    print(f"{tagged_or_not(lockpick_tagged)} Lockpick: {lockpick}")
    print(f"{tagged_or_not(big_guns_tagged)} Big Guns: {big_guns}")
    print(f"{tagged_or_not(survival_tagged)} Survival: {survival}")
    print(f"{tagged_or_not(unarmed_tagged)} Unarmed: {unarmed}")
    print(f"{tagged_or_not(barter_tagged)} Barter: {barter}")
    print(f"{tagged_or_not(speech_tagged)} Speech: {speech}")
    print(f"{tagged_or_not(medicine_tagged)} Medicine: {medicine}")
    print(f"{tagged_or_not(repair_tagged)} Repair: {repair}")
    print(f"{tagged_or_not(science_tagged)} Science: {science}")
    print(f"{tagged_or_not(small_guns_tagged)} Small Guns: {small_guns}")
    print(f"{tagged_or_not(sneak_tagged)} Sneak: {sneak}")
    print("")
    print("OTHER STATS:")
    print(f"Hit Points: {hit_points}")
    print(f"Hit Dice: {hit_dice_count}d{hit_dice}")
    print(f"Rad Resistance: {rad_resistance}%")
    print(f"Speed: {speed}")
    print(fill(f"Perks: {", ".join(perks_list)}", width=53))
    try:
        if(backgrounds_list[background] == "Vault Dweller"):
            with open("lists/side_effects.txt", "r") as file:
                side_effects_list = [line.strip() for line in file.readlines()]
            print(f"Side Effect: {side_effects_list[side_effect]}")
    except IndexError:
        pass
    print(fill(f"Inventory: {", ".join(inventory)}", width=53))
    print("")
    confirm_output = confirm(f"Would you like to save {character_name} to a file?[Y/N]: ")
    if confirm_output == True:
        output_character_sheet(species_list, backgrounds_list, perks_list, inventory)

def output_character_sheet(species_list, backgrounds_list, perks_list, inventory):
    with open(f"{character_name}.txt", "w", encoding="utf-8") as character_sheet:
        character_sheet.write((f"Character Name: {character_name}\n"))
        try:
            character_sheet.write(f"Species: {species_list[species]}\n")
        except IndexError:
            character_sheet.write("Species: Homebrew\n")
        try:
            character_sheet.write(f"Background: {backgrounds_list[background]}\n")
        except IndexError:
            character_sheet.write("Background: Homebrew\n")
        character_sheet.write("\n")
        character_sheet.write("S.P.E.C.I.A.L. STATS:\n")
        character_sheet.write(f"{tagged_or_not(strength_tagged)} Strength: {strength}\n")
        character_sheet.write(f"Strength Modifier: {strength_modifier}\n")
        character_sheet.write(f"{tagged_or_not(perception_tagged)} Perception: {perception}\n")
        character_sheet.write(f"Perception Modifier: {perception_modifier}\n")
        character_sheet.write(f"{tagged_or_not(endurance_tagged)} Endurance: {endurance}\n")
        character_sheet.write(f"Endurance Modifier: {endurance_modifier}\n")
        character_sheet.write(f"{tagged_or_not(charisma_tagged)} Charisma: {charisma}\n")
        character_sheet.write(f"Charisma Modifier: {charisma_modifier}\n")
        character_sheet.write(f"{tagged_or_not(intelligence_tagged)} Intelligence: {intelligence}\n")
        character_sheet.write(f"Intelligence Modifier: {intelligence_modifier}\n")
        character_sheet.write(f"{tagged_or_not(agility_tagged)} Agility: {agility}\n")
        character_sheet.write(f"Agility Modifier: {agility_modifier}\n")
        character_sheet.write(f"{tagged_or_not(luck_tagged)} Luck: {luck}\n")
        character_sheet.write(f"Luck Modifier: {luck_modifier}\n")
        character_sheet.write("\n")
        character_sheet.write("SKILLS:\n")
        character_sheet.write(f"{tagged_or_not(melee_tagged)} Melee Weapons: {melee}\n")
        character_sheet.write(f"{tagged_or_not(energy_tagged)} Energy Weapons: {energy}\n")
        character_sheet.write(f"{tagged_or_not(explosives_tagged)} Explosives: {explosives}\n")
        character_sheet.write(f"{tagged_or_not(lockpick_tagged)} Lockpick: {lockpick}\n")
        character_sheet.write(f"{tagged_or_not(big_guns_tagged)} Big Guns: {big_guns}\n")
        character_sheet.write(f"{tagged_or_not(survival_tagged)} Survival: {survival}\n")
        character_sheet.write(f"{tagged_or_not(unarmed_tagged)} Unarmed: {unarmed}\n")
        character_sheet.write(f"{tagged_or_not(barter_tagged)} Barter: {barter}\n")
        character_sheet.write(f"{tagged_or_not(speech_tagged)} Speech: {speech}\n")
        character_sheet.write(f"{tagged_or_not(medicine_tagged)} Medicine: {medicine}\n")
        character_sheet.write(f"{tagged_or_not(repair_tagged)} Repair: {repair}\n")
        character_sheet.write(f"{tagged_or_not(science_tagged)} Science: {science}\n")
        character_sheet.write(f"{tagged_or_not(small_guns_tagged)} Small Guns: {small_guns}\n")
        character_sheet.write(f"{tagged_or_not(sneak_tagged)} Sneak: {sneak}\n")
        character_sheet.write("\n")
        character_sheet.write("OTHER STATS:\n")
        character_sheet.write(f"Hit Points: {hit_points}\n")
        character_sheet.write(f"Hit Dice: {hit_dice_count}d{hit_dice}\n")
        character_sheet.write(f"Rad Resistance: {rad_resistance}%\n")
        character_sheet.write(f"Speed: {speed}\n")
        character_sheet.write(f"Perks: {", ".join(perks_list)}\n")
        try:
            if(backgrounds_list[background] == "Vault Dweller\n"):
                with open("lists/side_effects.txt", "r\n") as file:
                    side_effects_list = [line.strip() for line in file.readlines()]
                character_sheet.write(f"Side Effect: {side_effects_list[side_effect]}\n")
        except IndexError:
            pass
        character_sheet.write(f"Inventory: {", ".join(inventory)}\n")
if __name__ == "__main__":
    main()