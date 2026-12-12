# NFL-Win-Probability-Model

## Video

[Video](https://drive.google.com/file/d/1h7bOQexsx0BoKkl8z79agzaBg0CWOVJA/view?usp=sharing)

## Data Collection

All of the data came from the nflreadypy package in Python. It contains play-by-play, schedules, injuries, depth charts, draft picks, and pretty much
everything you can think of that is related to football. By using the proper function and extracting the appropriate information, I obtained all my predictors.
There was no outside data collection necessary, unless I needed to look up information when it came to the data collection process.

## Data Cleaning

This took considerably more time. Most of the data cleaning process came down to extracting the relevant columns from the data frames provided by the functions
within nflreadpy and joining the various datasets. For example, in order to capture the effect of injuries, I needed to extract the injuries from the injry data frame, match that to the player's snap share using the snap count data frame, and then match that to the player's position on the depth chart. Sometimes
there were duplicate values easily resolved by lookign up historical information online.

## Features

The main feature is an Elo rating, borrowed from chess. It establishes the relative strength of teams compared to their peers. A higher rating corresponds to
a better team. Most of the tuning revolved around appropriately adjusting a team's Elo rating, mainly through penalizing them for injuries.

## Modeling

I used XGBoost as my sole model for this project. XGBoost was appropriate for this project because it can capture complex, nonlinear relationships and 
interactions among NFL game features, such as team performance, Elo ratings, injuries, and quarterback adjustments. It performs well on structured tabular 
data, which matched my data.

## Visualizations

The visualizations are the tables in my notebook and video, displaying the game, probability of the winner according to ym model and Vegas and the actual winner.
