from pathlib import Path
import sys
import random
import argparse

parser = argparse.ArgumentParser(
    prog='fixed_seed_enemy_rando',
    description='Creates a non-ambiguous Archipelago\n random_enemy_preset for sharing exact enemy placements between players',
    epilog="Example: `python -m fixed_seed_enemy_rando.py -o \"no gundyr.txt\" -e \"Iudex Gundyr\" -e \"Champion Gundyr\"`",
    formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )

parser.add_argument('-o', '--output', default='enemy_rando_output.yaml', help="Path and name of output file")
parser.add_argument('-g', '--game', default='ds3', choices=['ds3', 'sekiro'], help="Select target game")
parser.add_argument('-n', '--no-dlc', default=False, action='store_true', help="No DLC enemies are to be used (for DS3 only)")
parser.add_argument('-e', '--exclude', action='append', help="Exclude this enemy from randomization. Can be used multiple times")
parser.add_argument('-v', '--verbose', action='store_true')

args = parser.parse_args()

excluded_enemies = args.exclude

if args.game == 'ds3':
    print('Grabbing DS3 enemies from DS3.txt...')
    file = open('DS3.txt', 'r')
elif args.game == 'sekiro':
    print('Grabbing Sekiro enemies from Sekiro.txt...')
    file = open('Sekiro.txt', 'r')

boss_names = []
boss_ids = []
excluded_bosses = []
miniboss_names = []
miniboss_ids = []
excluded_minibosses = []
basic_names = []
basic_ids = []
excluded_basics = []

for line in file:
    if line[0] == '#' or line[0] == '\n':
        continue

    split_line = line.split(';')

    if split_line[0] == 'Bosses':
        try:
            if split_line[3].strip() == 'DLC':
                if args.verbose:
                    print('Skipping DLC enemy ' + line)
                continue
        except IndexError:
            pass
        boss_names.append(split_line[1])

        if split_line[1] not in excluded_enemies:
            boss_ids.append(split_line[2])
        else:
            if args.verbose:
                print('Excluded boss: ' + line)
            excluded_bosses.append(split_line[1])

        continue
    elif split_line[0] == 'Minibosses':
        try:
            if split_line[3].strip() == 'DLC':
                if args.verbose:
                    print('Skipping DLC enemy ' + line)
                continue
        except IndexError:
            pass
        miniboss_names.append(split_line[1])
        if split_line[1] not in excluded_enemies:
            if args.verbose:
                print('Excluded miniboss: ' + line)
            miniboss_ids.append(split_line[2])
        else:
            excluded_minibosses.append(split_line[1])

        continue
    elif split_line[0] == 'Basic':
        try:
            if split_line[3].strip() == 'DLC':
                if args.verbose:
                    print('Skipping DLC enemy ' + line)
                continue
        except IndexError:
            pass
        basic_names.append(split_line[1])
        if split_line[1] not in excluded_enemies:
            if args.verbose:
                print('Excluded basic: ' + line)
            basic_ids.append(split_line[2])
        else:
            excluded_basics.append(split_line[1])

file.close()

print('Randomizing...')
for enemy in excluded_bosses:
    # Excluded enemy is not included, so duplicate a random one
    boss_ids.append(random.choice(boss_ids))
    if args.verbose:
        print('Created duplicate boss for excluded enemy ' + enemy + ': ' + boss_ids[-1])
for enemy in excluded_minibosses:
    miniboss_ids.append(random.choice(miniboss_ids))
    if args.verbose:
        print('Created duplicate miniboss for excluded enemy ' + enemy + ': ' + boss_ids[-1])
for enemy in excluded_basics:
    basic_ids.append(random.choice(basic_ids))
    if args.verbose:
        print('Created duplicate basic for excluded enemy ' + enemy + ': ' + boss_ids[-1])

print('All excluded enemies: ' + ', '.join(excluded_bosses + excluded_minibosses + excluded_basics))
unmatched_excludes = set(args.exclude) - set(excluded_bosses + excluded_minibosses + excluded_basics)
if unmatched_excludes:
    print('Excludes that didn\'t match any known enemy: ' + ', '.join(unmatched_excludes))

output = """
  random_enemy_preset:
    Enemies:
      # Bosses
"""

random.shuffle(boss_ids)

for enemy in boss_names:
  output = output + '      ' + enemy + ': ' + str(boss_ids.pop())


output = output + '\n      # Minibosses\n'

random.shuffle(miniboss_ids)

for enemy in miniboss_names:
  output = output + '      ' + enemy + ': ' + str(miniboss_ids.pop())


output = output + '\n      # Basic\n'

random.shuffle(basic_ids)

for enemy in basic_names:
  output = output + '      ' + enemy + ': ' + str(basic_ids.pop())


print('Writing results to ' + args.output + '...')
file = open(Path(args.output), 'w')
file.write(output)
file.close()

print('Done!')
