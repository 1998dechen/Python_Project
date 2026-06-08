"""
CP5639 Assignment 2
Blue v Red
Student Name: Dechen Zangmo
Date started: 4/2/2026

Pseudocode:
    main()
    wins = 0
    losses = 1
    choice = ""

    Welcome message

    While choice != "4"
        Display menu options
        Get choice

        if choice == "1"
            user_won = play_game()
            if user_won is True
                wins = wins + 1
            else
                losses = losses + 1
        else if choice == "2"
            display_stats(wins, losses)
        else if choice == "3"
            show_data_analysis()
        else if choice == "4"
            display_farewell(wins, losses)
        else
            Display error message


Function play_game()
    num_players (validate between 1-10)
    blue_team = list of names from user (validate not empty)
    red_team = load_red_team(num_players)

    While blue_team is not empty AND red_team is not empty
        Display teams
        user_choice (index of blue_team)
        blue_player = blue_team[user_choice]
        red_player = random choice from red_team

        prob_blue = len(blue_player) / (len(red_player) + len(red_player))
        winner = calculate_winner(blue_player, red_player, prob_blue)

        save_round_to_csv(blue_player, red_player, prob_blue, winner)

        if winner == "Blue"
            Remove red_player from red_team
        else
            Remove blue_player from blue_team

    if blue_team is empty
        Display "Red wins"
        Return False
    else
        Display "Blue wins"
        Return True
"""

# Importing python libraries

import random
import csv
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Constants
MIN_PLAYERS = 1
MAX_PLAYERS = 10
RESULTS_FILE = "blue_v_red_results.csv"
NAMES_FILE = "names.txt"


def main():
    """Run the main program loop and menu system."""
    # Ensure the data file exists before starting
    initialise_results_file()

    wins = 0
    losses = 0
    choice = ""

    print("Welcome to Blue v Red (DS version)")

    while choice != "4":
        print("\n1. Play Game | 2. Show Stats | 3. Show Data Analysis | 4. Quit")
        choice = input("Enter your choice: ")

        if choice == "1":
            user_won = play_game()
            if user_won:
                wins += 1
            else:
                losses += 1
        elif choice == "2":
            show_stats(wins, losses)
        elif choice == "3":
            show_data_analysis()
        elif choice == "4":
            show_farewell(wins, losses)
        else:
            print("Invalid choice.")


def initialise_results_file():
    """Create CSV file with header if it does not exist."""
    # os Used to check for existing data files
    if not os.path.exists(RESULTS_FILE):
        file = open(RESULTS_FILE, "w")
        # Header matching the starter code requirements
        file.write("blue_player,red_player,blue_length,red_length,"
                   "probability_blue,winner\n")
        file.close()


def play_game():
    """Handle the logic for a single game of Blue v Red."""
    num_players = get_valid_int("Enter the number of players in each team: ",
                                MIN_PLAYERS, MAX_PLAYERS)

    blue_team = []
    for i in range(num_players):
        # strip() Remove accidental spaces from start/end
        name = input(f"Enter name for player {i + 1}: ").strip()
        while name == "":
            print("You can't have an empty player name.")
            name = input(f"Enter name for player {i + 1}: ").strip()
        blue_team.append(name)

    red_team = load_computer_team(num_players)

    while len(blue_team) > 0 and len(red_team) > 0:
        print_teams(blue_team, red_team)

        print("Who will compete for your team?")
        for i, name in enumerate(blue_team, 1):
            print(f"{i}. {name}")

        prompt = f"Choose your player number (1-{len(blue_team)}): "
        choice_idx = get_valid_int(prompt, 1, len(blue_team)) - 1
        blue_player = blue_team[choice_idx]

        red_player = random.choice(red_team)
        print(f"Red chose {red_player}")

        # Determine winner based on name lengths
        len_b = len(blue_player)
        len_r = len(red_player)
        prob_blue = len_b / (len_b + len_r)

        if random.random() < prob_blue:
            print(f"{blue_player} (Blue) wins!")
            winner_name = blue_player
            red_team.remove(red_player)
        else:
            print(f"{red_player} (Red) wins :(")
            winner_name = red_player
            blue_team.remove(blue_player)

        # Save round data using the structure from the starter code
        append_to_csv(blue_player, red_player, len_b, len_r, prob_blue, winner_name)

    print_teams(blue_team, red_team)

    if len(blue_team) > 0:
        print("\nBlue wins the game :)")
        return True

    print("\nRed wins the game :(")
    return False


def show_data_analysis():
    """Load CSV into DataFrame and perform analysis using pandas and numpy."""
    # os module used to interact with the system and check file existence
    if not os.path.exists(RESULTS_FILE):
        print("No data available.")
        return

    # Load the data
    df = (pd.read_csv(RESULTS_FILE))

    # Blue win rate (using numpy.mean)
    # Identifying if the winner was the blue_player
    blue_won_rounds = np.where(df['winner'] == df['blue_player'], 1, 0)
    blue_win_rate = np.mean(blue_won_rounds) * 100


    # Average winner name length (using numpy.mean)
    winner_lengths = df['winner'].str.len().to_numpy()
    avg_len = np.mean(winner_lengths)

    print(f"Blue win rate: {blue_win_rate:.2f}%")
    print(f"Average winner name length: {avg_len:.2f}")

    # Visualizations in the form of graph
    plot_win_rate_by_length(df)
    plot_name_length_distribution(df)


def plot_win_rate_by_length(df):
    """Display a bar chart of Win Rate by Blue Player Name Length."""
    # Create a boolean column for blue winning
    df['is_blue_win'] = df['winner'] == df['blue_player']

    # Group by blue_length and calculate win rate
    stats = df.groupby('blue_length')['is_blue_win'].mean()

    # Creates and displays a bar chart showing win rate by blue player name length
    plt.figure()
    stats.plot(kind='bar', color='blue')
    plt.title("Win Rate by Blue Player Name Length")
    plt.xlabel("Blue Name Length")
    plt.ylabel("Win Rate")
    plt.show()


def plot_name_length_distribution(df):
    """Display a histogram of blue player name lengths."""
    plt.figure()
    plt.hist(df['blue_length'], bins=range(min(df['blue_length']), max(df['blue_length']) + 2),
             edgecolor='black', color='blue')
    plt.title("Distribution of Blue Player Name Lengths")
    plt.xlabel("Length of Name")
    plt.ylabel("Frequency")
    plt.show()


def append_to_csv(blue, red, len_b, len_r, prob, winner):
    """Append a single round's data to the CSV file."""
    file = open(RESULTS_FILE, 'a', newline='')
    writer = csv.writer(file)
    writer.writerow([blue, red, len_b, len_r, prob, winner])
    file.close()


def load_computer_team(size):
    """Load random names from file names.txt for the computer team."""
    names = []
    # Using 'with' statement is a safer pattern for file handling
    with open(NAMES_FILE, 'r') as infile:
        for line in infile:
            names.append(line.strip())

    # shuffling the names for red team
    random.shuffle(names)
    return names[:size]


def get_valid_int(prompt, low, high):
    """Get an integer from the user and validate it is within range."""
    valid = False
    value = 0
    while not valid:
        user_input = input(prompt)
        if user_input.isnumeric():
            value = int(user_input)
            if low <= value <= high:
                valid = True
            else:
                print(f"Invalid input. Please enter a number between {low} and {high}.")
        else:
            print("Invalid input. Please enter a whole number.")
    return value


def show_stats(wins, losses):
    """Display the win/loss records neatly aligned."""
    total = wins + losses
    win_percentage = (wins / total * 100) if total > 0 else 0.0

    # Align labels and values vertically for better readability
    print(f"{'Wins:':<8} {wins}")
    print(f"{'Losses:':<8} {losses}")
    # Use :.1f to ensure it shows 33.3 or 0.0
    print(f"{'Win %:':<6} {win_percentage:.1f}")


def print_teams(blue, red):
    """Display current players in both teams."""
    print(f"\nBlue Team: {' '.join(blue)}")
    print(f"Red Team: {' '.join(red)}")


def show_farewell(wins, losses):
    """Display the final message based on performance."""
    if wins > losses:
        print("Farewell champion!")
    else:
        print("Goodbye and better luck next time.")


main()