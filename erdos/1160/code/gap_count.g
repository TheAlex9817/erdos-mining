# Exact number of groups of each order n <= 2000, from the SmallGroups library.
#
# Run from erdos/1160 (the directory that contains data/ and logs/):
#   gap -q -b code/gap_count.g > logs/gap_count.log
#
# The library covers every order n <= 2000 except n = 1024
# (see https://www.gap-system.org/Packages/smallgrp.html), so 1024 is printed
# as NA.  Output lines are CSV: "n,count" (NA where the library has no data).
LoadPackage("smallgrp");;
Print("# GAP ", GAPInfo.Version, "\n");
Print("# smallgrp ", InstalledPackageVersion("smallgrp"), "\n");
Print("# n,NumberSmallGroups(n)\n");
for n in [1..2000] do
  if SmallGroupsAvailable(n) then
    Print(n, ",", NumberSmallGroups(n), "\n");
  else
    Print(n, ",NA\n");
  fi;
od;
QUIT;
