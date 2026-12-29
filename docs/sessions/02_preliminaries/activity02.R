# 0 Description -----------------------------------------------------------
# Session 2 activity: a first look at a vector and a raster
#
# Place: Luxembourg. Both files come with the terra package, so there is
# nothing to download.
# Run the script one line at a time (Ctrl+Enter, or Cmd+Return on a Mac).
# Write your code under each task and your answer after "ANSWER:".

# 1 Libraries --------------------------------------------------------------
library(sf)       # vector data
library(terra)    # raster data
library(dplyr)    # filter(), arrange() and friends
library(ggplot2)  # plots

# 2 User Data ---------------------------------------------------------------
# system.file() finds a file that was installed along with a package
cantons_file <- system.file("ex/lux.shp", package = "terra")
elev_file    <- system.file("ex/elev.tif", package = "terra")

# 3 Load the data -------------------------------------------------------------
# TASK:        Load both files. Name the vector `cantons` and the raster `elev`.
# DATA:        cantons_file (12 districts, called cantons)
#              elev_file (elevation in meters)
# DELIVERABLE: The class of each object.


# ANSWER:

# 4 Vector properties ---------------------------------------------------------
# TASK:        Describe the vector layer.
# DATA:        cantons
# DELIVERABLE: Number of features, number of attribute columns (not counting
#              geometry), geometry type, and CRS name.


# ANSWER:

# 5 Raster properties ---------------------------------------------------------
# TASK:        Describe the raster layer.
# DATA:        elev
# DELIVERABLE: Number of rows, columns and cells; the cell size with its
#              units; the lowest and highest elevation.


# ANSWER:

# 6 Map them together ----------------------------------------------------------
# TASK:        Make one map: elevation, with the canton outlines on top.
# DATA:        elev, cantons
# DELIVERABLE: The map.



# 7 dplyr on a vector ------------------------------------------------------------
# TASK:        Find the cantons with more than 30,000 people, ordered from
#              most to fewest people.
# DATA:        cantons (NAME_2 = canton name, POP = number of people)
# DELIVERABLE: The canton names, in order.


# ANSWER:

# 8 ggplot on a vector -------------------------------------------------------------
# TASK:        Make a scatter plot of population by area. Label both axes,
#              with units.
# DATA:        cantons (AREA = square kilometers, POP = number of people)
# DELIVERABLE: The plot.



# 9 Read a help page ------------------------------------------------------------------
# TASK:        Find the mean elevation of Luxembourg with terra's global()
#              function. Use its help page.
# DATA:        elev (cells outside the border hold no data)
# DELIVERABLE: The mean elevation, and the full call you used.


# ANSWER:
