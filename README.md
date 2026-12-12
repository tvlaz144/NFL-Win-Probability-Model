# NFL-Win-Probability-Model

## Video

[Video](https://drive.google.com/file/d/1h7bOQexsx0BoKkl8z79agzaBg0CWOVJA/view?usp=sharing)

## Data Collection

My project is a model that predicts the probability of the home team winning and NFL game before kickoff. I used the 2012-13 through the 2024-25 seasons as a
training dataset, the 2025-26 season as validation, and used data from Weeks 1-7 of the 2025-26 season to construct a dataset for predicting outcomes from
Week 8 onwards.

All of the data came from the nflreadypy package in Python. The package contains various functions that use GitHub workflows to automatically scrape relevant
data from NFL APIs, ESPN, and any other websites that contain data releated to the NFL. It updates this information daily. To obtain new information, all you
need to do is to import the function again. Some of the relevant data used for this project was: play-by-play data, schedules, depth charts, injuries, and snap
counts. 

Play-by-play data contains information for what happens on every single snap of every single NFL game since the 1999 season. The dataset is quite large
because it has a column for anything you think might be tracked on a given NFL play. Some examples of columns are: down, distance to a first down or touchdown,
quarter, yards gained, player who threw ball (if a pass), player who ran the ball (if a run), and a slew of advanced stats. The most relevant one for this
project is expected points added (EPA), which I will expound upon later.

The schedule data contains all logistical information for each game, such as who played, where they played, and when they played.

The depth chart data gets updated everyday and contains data for who is playing for each NFL team. For example, every team has multiple quarterbacks on the
roster, but only plays one at a time. In order to identify this primary quarterback, I used the depth chart data because the primary player at quarterback,
as well as at any other position, will be rank one on the depth chart.

Injuries contains a list of all injured players for each team in each week. It includes the severity of the injury as well.

Snap counts contains information for how often a player plays. Each play in an NFL game is referred to as a "snap." Therefore, a player's snap count just tells
you how often they're in the game. This will be useful when combined with the injury dataset, in order to properyl penalize a team not just for the number of
injury players they have, but also the specific players that are injured. I will expound on this later.

## Data Cleaning

This was the largest part of this project. Most of this project came down to extracting the relevant information from the above datasets and joining it all
into one dataset for my model to use. Besides determing which features I wanted to use, I had to deal with differences in how each dataset stores information.
For example, in the injury dataset, the unique identifier for a player is their gsis_id. In the snap counts dataset, however, the unique identifier is 
their pfr_player_id, so in order to properly match a player's injury history to their playing time, I had to normalize the ID system.

Something else that needed to be normalized was the temporal information. The scheduling data provides times in EST but the depth chart data uses UTC. Thus,
in order to properly match a depth chart entry to the associated game, I had to standardize the times to UTC. 

A trivial task, but ubiquitous one, was standardizing the team abbreviations used in the various datasets. Each team has a shorthand abbreviation associated
with their data. For example, the Kansas City Chiefs are referred to simply as KC. As you can see, the abbreviations are tied to the team's location. Because
of this, when a franchise switches locations, its abbreviation changes. The three teams this happened to are: the Chargers, who moved from San Diego to Los 
Angeles; the Rams, who moved from St. Louis to Los Angeles; and the Raiders, who moved from Oakland to Las Vegas. Because of this, I had to convert the
abbreviations associated with their previous locations to match their current abbreviations, or else these teams would have inaccurate or missing data.

The most arduous section of the data cleaning proces was the quarterback depth charts. NFL teams get injuries every week, sign new players, or demote and
promote players, based on performance. As such, there are a plethora of moving pieces every week, making data entry errors inevitable. Surprisingly, the raw
datasets did a pretty good job, but with hundreds of thousands of rows, even 95% accuracy leaves many cases that needed to be handled accurately. My goal
was to match the starting quarterback to each game from the scheduling data. To do this, I joined the datasets, but there were still some missing values.
Most of these occurred because the depth chart data didn't have anyone listed as position one for quarterback that week. I resolved this issue by using the
next highest position on the depth chart. After that, there were some data entry errors where the gsis_id for the quarterback that week wasn't entered and thus
the join produced a null value. To rectify this, I looked up the stats for the game online, saw who played quarterback, and manually set them as the
quarterback for that week. This happened only three times, so doing it manually, rather than writing code to automate the process, is not an issue. 

Another major choice I had to make is what time period I wanted to use for my data. I could use all available data, but the NFL in 2026 looks very different
from the NFL in 1999, so including older data may cause the model to learn trends from an archaic system. Still, I needed enough data for the model to properly
train itself on. I settled on using data from 2012 onwards because I think it balanced the two extremes well, as well as enabling me to have complete data for
every row of my training dataset. What I mean by that is that not all datasets began being compiled in the same year. While the play-by-play data had been
compiled since 1999, the snap count data started being compiled in 2013. Because of this, I wanted my model to include all the relevant data. Having no snap
count data for 2012 is not an issue, as I will outline in my modeling section.

## Features

The main features for my model are: the home team, whether or not the game was a division game, the number of rest days the team had, a rolling average of 
advanced statistics, and an Elo rating. My model modeled the probability of the home team winning, so that was the main outcome variable. I chose the home team
because being at home should give a team a slight advantage, as their fans will be in the stands, they'll be comfortable in the weather, if that's an issue,
and they won't have had to travel and potentially be unrested. I also included whether or not the game was a division game because when you play a common
opponent, you become accustomed to their tendencies and thus, a game that might look lopsided on paper can be closer than expected because of the familiarity
between the two teams. As I mentioned, home teams have an advantage because they don't have to fly across the country to play, enabling them to be well-rested.
That makes rest a significant factor, so I included the number of rest days a team had before the game as a predictor. A team with more rest days will have
players that are more energized and have had more time to prepare a gameplan for their opponent.

The two main predictors are the rolling statistical average and the Elo rating. I will expound upon the rolling statistical average first. As I mentioned
earlier, my project makes use of EPA. In order to calculate EPA, you consider the entire situation of the offense, such as where they have the ball, how much
time is on the clock, the quarter, the weather, etc. Then, you look for examples of teams being a similar situation historically. Using the historical
situations, you look at what the outcome of the entire drive was in terms of how many points were scored. For example, if a team has the ball on their 44 yard
line, with two timeouts, and 1:57 left in the second quarter, you can analyze all situations similar to that and you record how many points the offense ends
up scoring in that situation. By summing up all the points that ended up being scored from similar situations and dividing that by all such situations, you
find the Expected Points of a team in that situation. Now, back to the current situation. You know their current Expected Points value. Then, record the
outcome of the play. For that new situation, you again look at all similar historical situations and calculate the Expected Points for that new situation.
Then, by subtracting the Expected Points value for the old situation from the Expected Points value for the new situation, you calculate the EPA for the play
the offense ran. By doing this for every play a team runs in a game, you get a team's EPA per game. As you might expect, a good offense will have a high EPA
per play and a poor offense will have a low EPA per play. Conversely, a stout defense will have a low EPA per play and a porous one will have a high EPA per
play. Then, in order to quantify a team's recent performance, I calculated their EPA per game over their last five games. This is because recent performance
should play a large role in upcoming games. If you just use historical data, a team that was poor early in the season, but improved later on in the year, won't
have that improvement captured using a more holistic statistic. As such, by calculating rolling averages for offensive and defense EPA per game for each team,
I could quantify a team's recent performance, which compliments my other main predictor, the Elo rating, very well.

An Elo rating is a statistic that measure's a participant's relative strength to their peers. It's most commonly used in chess. For this project, I implemented
the same Elo rating framework for NFL teams. At the beginning, all teams have an average Elo rating of 1500. If a team wins, their Elo rating improves. If they
lose, their rating goes down. Defeating a team with a higher Elo rating improves your score more than defeating a team with a low Elo rating. Additionally,
winning by 30 points conveys more information than winning by 1 point, so the effect of a win or loss was multiplied by the magnitude of the size of the
victory or defeat. 

Modifying the Elo rating was the main aspect of feature extraction. For example, if a team has injured players, their relative strength decreases due to those
injuries. Because of this, based on the number of injured players, the relative importance of those injured players, and the severity of the injuries, I
applied a pregame deduction to the team's Elo rating. The relative importance aspect of this took the most time and consideration. The way I calculated the
relative importance of a player was by using a weighted average of their historical snap share and snap share for the current season, with more weight given
to the current season as the season progressed. To do this, I used the snap count dataset. I looked at what position a player played, paying particular
attention to which side of the ball they played on. Then, over their entire career, I logged how many potential snaps they could have played and divided that
by how many snaps they played. The idea is that the most important players to a team will play the largest share of snaps. Then, by applying this weighted
coefficient to each player, I could calculate the a team's injury burden that week and appropriately penalize their Elo before the game. Pregame Elo penalties
are particularly important because injuries can happen between games. Without a pregame penalty, the effect of significant injuries won't be felt until several
weeks in when the rolling averages and Elo rating catches up. For particularly influential positions, like quarterback, not having an immediate decrease
would lead to erroneous predictions.

In order to address the effect of a team losing their starting quarterback, I handled them directly. I needed a system that could both penalize a team
immediately and reverse that penalty if the starter returned. Because of this, I calculated a unique statistic for each quarterback called qb_val. Using
a weighted average of a quarterback's career EPA per play and EPA per play for the current season, I could construct a statistic that functioned similar to
an Elo rating for quarterbacks. In case there's any confusion about this, a player's EPA refers to the the EPA added for plays they're directly involved in.
Using this statistic, I dynamically assessed a quarterback's performance then then penalized a team's Elo for their game in Week X by comparing the qb_val
rating for their expected starting quarterback in Week X to the qb_val of the quarterback who played in Week (X-1). If the same quarterback played, this
penalty would be 0 because it would subtract his qb_val value from his qb_val value. If it was a different quarterback, the Elo would adjust properly. I
prefer this system to any alternatives because it also considers what happens when a quarterback playing poorly gets benched for someone else. In that case,
the team's performance may improve and the difference between qb_val values will reflect that and improve the Elo rating. 

## Modeling

I used XGBoost as my sole model for this project. XGBoost was appropriate for this project because it can capture complex, nonlinear relationships and 
interactions among NFL game features, such as team performance, Elo ratings, injuries, and quarterback adjustments. It performs well on structured tabular 
data, which matched my data. In addition to the main features of XGBoost and all decision tree models, such as the depth and learning rate, I implemented
several unique methods.

The most important decision I made regards the Elo ratings. When explaining them earlier, I mentioned that every team starts with an average Elo rating, which
I set at fifteen hundred. A major flaw of this decision is that my data started in 2012, but the NFL did not. At the start of the 2012 season, all 32 teams had
the same Elo rating, but that wouldn't accurately reflect the teams' relative strengths at that moment in time. Because of this, I didn't want my model to
learn based on those erroneous Elo ratings. To rectify this, I implemented a process similar to a burn-in period in Markov Chain Monte Carlo (MCMC) modeling.
In MCMC, the goal is to draw samples from a Markov chain that has a station distribution mathcing the target distribution. To reach that stationary
distribution, the Markov chain needs to run through many iterations. Because of this, the the initial samples from the Markov chain, referred to as the burn-in
period, are discarded. For this model, I treated the 2012 season as that burn-in period. That is why I mentioned the snap counts not being available in 2012 as
not being an issue. This allowed for the Elo ratings and rolling averages to naturally sort themselves out, without me placing a prior on them. A potential
shortcoming of this method is 2012 not being a long enough burn-in period. As with MCMC, there's no theoretical answer to know when your chain has converged.
I think one season was enough, based on my results, but experimenting with a longer burn-in period could produce superior results.

In addition to that, there are several decisions I made to get a functioning model, which I will address here. Addressing these decisions also discusses the
potential flaws and shortcomings in my dataset, as I did with the burn-in period. One such decision I made concerns the weighted coefficients for the relative
importance of an injured player. Weighing by snap share makes sense, but snap share alone doesn't account for ability. A player who is one of the very best at
his position can play 100% of the snaps, but so can a player who is average. Losing an elite player should matter more than an average player and snap share
alone cannot account for every nuance. To accomplish this, I would have to calculate an equivalent of qb_val for every player in the dataset, which would take
a very, very long time, and while it should improve my model, the improvement might not be substantial enough to warrant the amount of work it will take.

Another decision I made regarding the weighted coefficients is how to handle players who have no historical snap share. For example, a rookie, by definition,
cannot have a prior snap share. In such situations, I assigned a default weighted coefficient value of 0.25 to the player. I made it low because most players
with no prior snap share likely aren't going to play very often anyway. However, this does undervalue high draft picks. A better prior would take into account
a player's draft pick and the average playing time of their position and their rank on the depth chart. Again, this would be a substantial amount of work. A
similar decision was made regarding the priors for qb_val. If a player has no historical data to calculate their historical performance from, I assigned them
a prior of -0.1. The prior is negative because most backups won't play very often, but this undervalues rookie quarterbacks who start immediately after being
drafted. A better prior would take into account a player's draft pick.

Something else I needed to account for is the five-game rolling average. Because a team needs to play a game in order to calculate these stats, in Week 1,
it's impossible to have a rolling average predictor. I rectified this by using the rolling average from the previous season. This solved the issue, but it
doesn't take into account any changes that occurred over the offseason.

Additionally, because my model makes predictions before the game, anything that happens during the game that can influence the outcome, such as an important
player getting injured, won't be taken into consideration by my model. This has to do with my model's goals, though, not the modeling process.

Beyond this, the modeling procedure was the standard decision tree modeling procedure: tune the parameters on the training data and test on the validation 
data.

## Visualizations

The visualizations are the tables in my notebook and video, displaying the game, probability of the winner according to ym model and Vegas and the actual 
winner. Below is an example of the table for the Week 13 matchups.

Matchup	Home Team	XGBoost Home Win Probability	Vegas Home Win Probability	Actual Winner	Model Correct	Vegas Correct
KC @ LA	   LA	             54.3%	                         52.0%	                 KC	            No	             No
DET @ ATL  ATL	             24.7%	                         26.9%	                DET	           Yes	            Yes
JAX @ CHI  CHI	             50.8%	                         60.8%	                CHI	           Yes	            Yes
CIN @ CLE  CLE	             41.4%	                         25.3%	                CLE	            No	             No
GB @ NO	   NO	             37.2%	                         27.9%	                 GB	           Yes	            Yes
SF @ NYG   NYG	             21.8%	                         25.0%	                 SF	           Yes	            Yes
LAC @ TB   TB	             72.7%	                         71.1%	                 TB	           Yes	            Yes
WAS @ TEN  TEN	             23.1%	                         35.2%	                TEN	            No	             No
PHI @ ARI  ARI	             41.7%	                         35.0%	                ARI	            No	             No
MIA @ DEN  DEN	             82.9%	                         91.4%	                DEN	           Yes	            Yes
CAR @ MIN  MIN	             64.2%	                         71.7%	                MIN	           Yes	            Yes
BUF @ NE   NE	             29.5%	                         21.0%	                 NE	            No	             No
HOU @ PIT  PIT	             57.8%	                         45.7%	                PIT	           Yes	             No
DAL @ SEA  SEA	             80.8%	                         68.5%	                SEA	           Yes	            Yes

In addition, I calcuated the accuracy, Brier score, and log loss for both Las Vegas and my model. The results are below:

Model	Accuracy	Brier Score	    Log Loss
XGBoost	73.3%	    0.1883	        0.5594
Vegas	72.1%	    0.1858	        0.5518

As seen in the accuracy column, my model outperformed Las Vegas's predictions over this time period. By addressing the flaws outlined in the modeling section,
I suspect my average could be even higher.

There main area my model can still improve is situations where a team's starting quarterback gets injured before a game. I dealt with this using the qb_val
penalty, but its magnitude should be higher. More tuning for that parameter is necessary.
