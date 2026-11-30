import random
# Initialize global variables for tracking character information like stats,
# skills, species/subspecies and background
# these are made global so that multiple functions can reference and modify them

# Stats start at and have an absolute minimum of 1
# And max out at 10
strength = 1
perception = 1
endurance = 1
charisma = 1
intelligence = 1
agility = 1
luck = 1
SPECIAL_MAXIMUM = 10

# Stat modifiers are derived from the formula of the Stat - 5
strength_modifier = -4
perception_modifier = -4
#etc.

# Tagged stats receive a bonus to saving throws, and need to be communicated to the user
strength_tagged = False
perception_tagged = False
#etc.

# Species give Stat bonuses which can not be removed
# effectively raising the stat floor above 1. These variables track that
strength_minimum = 1
perception_minimum = 1
#etc.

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
#Luck has no skills

# Tagged skills receive a starting bonus of +15
# and have other minor gameplay implications
# and must be communicated to the user
melee_tagged = False
energy_tagged = False
explosives_tagged = False
#etc.

# (Most) Species give tagged skills. Tagged skills given by species can not be untagged
# and so their status being locked needs to be tracked
melee_locked = False
energy_locked = False
explosives_locked = False
# etc.

# SPECIAL points are spent by the user to increase their S.P.E.C.I.A.L. stats.
# Most species get 33 points. Humans get 35.
# Track remaining points to distribute
special_points = 33

# All characters get to choose one free tag skill
# except humans, which get three.
tags_left = 1

def main():
    # input lists of species/subspecies and backgrounds
    # The user will select species and subspecies simultaneously
    # As I am unsure how I would associate them with each other with the modular approach I've taken
    with open("species.txt", "r") as file:
        species_list = [line.strip() for line in file.readlines()]
    with open("backgrounds.txt", "r") as file:
        backgrounds_list = [line.strip() for line in file.readlines()]
    # print some sort of header to the console
    # likely modeled after Fallout terminals
    # for the sake of aesthetics
    print_header()
    # Prompt user to select species
    species = input_species_choice()
    # Humans get more tagged skills and S.P.E.C.I.A.L. points
    # Using the text value rather than the integer to prevent
    # bugs if more species are added, shifting where Human is
    # on the list
    if species_list[species] = "Human":
        special_points += 2
        tags_left += 2
    # The Worker subspecies of Synths (synthetic humans) get a choice on
    # whether to tag Science or Barter.
    if species_list[species] = "Gen. 2 Worker Synth":
        worker_synth_tag_select()
    if species_list[species] = "Gen. 3 Worker Synth":
        worker_synth_tag_select()
    # assign S.P.E.C.I.A.L. points to stats
    distribute_special()
    #Update special modifiers now that special has been distributed
    calculate_special_modifiers()
    # Prompt user to select a background
    background = input_background_choice()
    # Selecting a tagged skill/ tagged skills
    distribute_skill_tags()
    #
    calculate_skills()
    print_character_sheet()
main()