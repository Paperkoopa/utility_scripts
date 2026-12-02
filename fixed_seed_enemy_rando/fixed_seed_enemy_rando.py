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

excluded_enemies = args.exclude or []

if args.game == 'ds3':
  print('Grabbing DS3 enemies from DS3.txt...')
  file = open('DS3.txt', 'r')
elif args.game == 'sekiro':
  print('Grabbing Sekiro enemies from Sekiro.txt...')
  file = open('Sekiro.txt', 'r')

bosses = []
boss_ids = []
excluded_bosses = []
minibosses = []
miniboss_ids = []
excluded_minibosses = []
basic = []
basic_ids = []
excluded_basics = []

for line in file:
  if not line.strip() or line.lstrip().startswith('#'):
    continue

  split_line = line.split(';')

  if split_line[0].strip() == 'Bosses':
    try:
      if args.no_dlc and split_line[3].strip() == 'DLC':
        if args.verbose:
          print('Skipping DLC enemy ' + line)
        continue
    except IndexError:
      pass
    bosses.append((split_line[1].strip(), split_line[2].strip()))

    if split_line[1].strip() not in excluded_enemies:
      boss_ids.append(split_line[2].strip())
    else:
      if args.verbose:
        print('Excluded boss: ' + line)
      excluded_bosses.append(split_line[1].strip())

    continue
  elif split_line[0].strip() == 'Minibosses':
    try:
      if args.no_dlc and split_line[3].strip() == 'DLC':
        if args.verbose:
          print('Skipping DLC enemy ' + line)
        continue
    except IndexError:
      pass
    minibosses.append((split_line[1].strip(), split_line[2].strip()))
    if split_line[1].strip() not in excluded_enemies:
      miniboss_ids.append(split_line[2].strip())
    else:
      if args.verbose:
        print('Excluded miniboss: ' + line)
      excluded_minibosses.append(split_line[1].strip())

    continue
  elif split_line[0].strip() == 'Basic':
    try:
      if args.no_dlc and split_line[3].strip() == 'DLC':
        if args.verbose:
          print('Skipping DLC enemy ' + line)
        continue
    except IndexError:
      pass
    basic.append((split_line[1].strip(), split_line[2].strip()))
    if split_line[1].strip() not in excluded_enemies:
      basic_ids.append(split_line[2].strip())
    else:
      if args.verbose:
        print('Excluded basic: ' + line)
      excluded_basics.append(split_line[1].strip())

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
    print('Created duplicate miniboss for excluded enemy ' + enemy + ': ' + miniboss_ids[-1])
for enemy in excluded_basics:
  basic_ids.append(random.choice(basic_ids))
  if args.verbose:
    print('Created duplicate basic for excluded enemy ' + enemy + ': ' + basic_ids[-1])

if (excluded_bosses + excluded_minibosses + excluded_basics):
    print('All excluded enemies: ' + ', '.join(excluded_bosses + excluded_minibosses + excluded_basics))
unmatched_excludes = set(excluded_enemies) - set(excluded_bosses + excluded_minibosses + excluded_basics)
if unmatched_excludes:
  print('Excludes that didn\'t match any known enemy: ' + ', '.join(unmatched_excludes))

output = """
  random_enemy_preset:
    # The YAML preset for the static enemy randomizer.
    #
    # See the online enemy randomization documentation for all available options.
    # Include this as nested YAML. For example:
    #
    #   random_enemy_preset:
    #     RemoveSource: Ancient Wyvern; Darkeater Midir
    #     DontRandomize: Iudex Gundyr
    Enemies:
      # Bosses
"""

random.shuffle(boss_ids)
for enemy in bosses:
  output += '      ' + enemy[0] + ' ' + enemy[1] + ': ' + str(boss_ids.pop()) + '\n'

output += '\n      # Minibosses\n'
random.shuffle(miniboss_ids)
for enemy in minibosses:
  output += '      ' + enemy[0] + ' ' + enemy[1] + ': ' + str(miniboss_ids.pop()) + '\n'


output += '\n      # Basic\n'
random.shuffle(basic_ids)
for enemy in basic:
  output += '      ' + enemy[0] + ' ' + enemy[1] + ': ' + str(basic_ids.pop()) + '\n'

output = output.rstrip() + '\n'

print('Writing results to ' + args.output + '...')
file = open(Path(args.output), 'w')
file.write(output)
file.close()

print('Done!')
