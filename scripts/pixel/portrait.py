"""Enricko's profile picture as pixel art: a cat and fox mix, drawn by hand on 96 x 96 pixels.

. background, W a b c d fur from light to dark, I ink, t u dark fur tips, p q inner ear,
h e f eyes, n nose, 1 to 5 the scarf.
"""

PALETTES = {
    "color": {
        ".": "#1d2f3a", "W": "#fdf8f1", "a": "#dcdbea", "b": "#b3b2d0", "c": "#8583ab", "d": "#545179", "I":
        "#221d33", "p": "#eab0ab", "q": "#c07e8c", "t": "#7e7c98", "u": "#5d5b78", "h": "#fdf8f1", "e":
        "#ffd27a", "f": "#cf7f35", "1": "#8d92a6", "2": "#6d7288", "3": "#53576c", "4": "#3b3e52", "5":
        "#2a2b3b", "n": "#3a2a3c"
    },
    "ink": {
        ".": "#1a1a1c", "W": "#f7f7f5", "a": "#dadade", "b": "#b2b2b9", "c": "#85858e", "d": "#56565f", "I":
        "#1e1e22", "p": "#a6a6ae", "q": "#74747d", "t": "#8d8d96", "u": "#6a6a73", "h": "#f7f7f5", "e":
        "#a9a9b2", "f": "#4d4d56", "1": "#83838b", "2": "#66666e", "3": "#4d4d54", "4": "#36363c", "5":
        "#27272b", "n": "#1e1e22"
    },
}

ROWS = [
    "................................................................................................",
    "................................................................................................",
    "................................................................................................",
    "................................................................................................",
    "................................................................................................",
    "................................................................................................",
    "................................................................................................",
    "................................................................................................",
    "........................................................................t.......................",
    "......................................................................ttt.......................",
    ".....................................................................tttt.......................",
    "...................................................................WWtttt.......................",
    "..................................................................WWppttt.......................",
    "...........................................W....................WWWpppWtt.......................",
    "...........................................WW........WW........WWpppppWWWt......................",
    ".....................................W....WWW......WWWW.......WWppppppqqWW......................",
    ".....................................aWW..WWWWWWWWWWWWW.....WWWppppppWqqWW......................",
    "......................................WWWWbWWWWWWWWWbWWWWWWaaWpqpppppWqqqW......................",
    "................................aaW..WWWWWbbWWWWWWWbbWWWWWaWWpqqappppWqqqW......................",
    "..................................aWWWWWWWWbWWWWWWWbWWWWWWWWpqqqapppWqqqqW......................",
    "...................................WWWWWWWWbbWcWWWbbWWWWWWWWqqqWapppWqqqqW......................",
    ".............t....................WWWWWWWWWWbWcWWWbWWWWWWWWWWWWWappWqqqqqW......................",
    ".............ttttW.......W.......WWaaaaaaWWWbbccWbbWWWaaaaaaWWWWappWaqqqqW......................",
    "..............ttWWWWWWWWWWWWWWWWWWWWWWWWWaaWWbWcWbWWaaaWWWWWaWWWWppWaqqqqW......................",
    "..............ttpWWWWWWWWWWWWWWWWWWWaaWWaaaaaWbcbbWaaWWWWaWWWaaWWWWWaqqqqW......................",
    "..............ttpppppWWWWWWWWWWWWWWaaWaaaWWWaWbbbWaaWWWWWaaaWWaaWWWWaqqqqW......................",
    "..............WpppppppppppppppWWWWaaaaaWWWWaaWWcWWWWWWbaaWWaaWWaaWWWaqqqWW......................",
    "...............pqqpppppppaWWapWWaaaaaWWWWaaaWbWccWWWWWbbaaWWWaaWaaWWqqqqWW......................",
    "...............WpqqqqqqqqqaaWWWaaaaWWWWaaaWWbbaWcWWaWWWbbaaWWWaaWWaWWqqqWW......................",
    "................pqqqqqWaqqqqWWaaaaWWWWaaWWWWbaaWcWWaaWWWWbWaWWWaaWaaWWqqWWa.....................",
    "................WpqqqqaWWWaWWWaaaWWWWaaWWWWbaaWWccWWaWWWadbWaWWWaaWaaWWWWW......................",
    ".................pqqqqqaWWWWWaaaWWWWaaWWWWbbaaWWWcWWaWWWadbWaaWWWaWWaWWWWW......................",
    ".................WpqqqqqaWWWWaaaWWWaaWWWWbbaaadWWWWWaaWWadbbWaWWWaaWaaWWWW......................",
    "..................WpqqqqqWWWaWaWWWaaWWWWbbaaadWWWWWWWaWWadWbWWaWWWaWWaWWWW......................",
    "...................WqqqqWWWWaaaWWWaWWWWWWaaaadWWWWWWWaWWadWbWWaWWWaWWaWWWWW.....................",
    "...................WWqqqWWWaaaWWWaWWWWWWaaaadWWWWWWWaaWaadabbWaabWaaWaaWWWWWW...................",
    "....................WWqqWWWaWWWWWaWWbbWaaaadaaaaaWWWaWWaadaWbWWabbWaWWaWWWWWWWW.................",
    "......................WWWWWWWWWWWWWWbWaaaaadaaaaaWWWaWWadcaabbWaWbWaWWaWWWWWWaaa................",
    "....................WWWWWWWWWWWWWWWbWWaaaadaaaaaWWWWaWaadcaaabWaabbWWWWWWWWWa...................",
    "....................aaWWWWWWWWWWWWbWaaaaddaaaaaaWWWaaWaadacaabbWWabWWaWWWWWW....................",
    "......................WWWWWWWWbWWbbaaaadaaaaaaaaWWWaWaadaaacaabWWaabWaaWWWWW....................",
    "......................WWWWaWWbaWbbaacddaadddddaaWWaaWaadaaacaabbWaabbaaWWWWW....................",
    "......................WWWaaWbbabbaacddddddaaaaaWWWaWaadaaaaacaabWcaabcaaWWWWW...................",
    ".....................WWWaaabbaabaccaaaaaaaaaaaaWWaaaaadddddddcaaacaabcaaaWWWWW..................",
    "...................WWWaaaacbaacacWWaaaaaaaaaaaaWWaWaadWWWWaaadcaaacaabcaaaaaaaa.................",
    ".................aaaaaaaccWaacWcWWWWWWWWWWWaaaWWaaaadWWaaaaaaaacabWcaaWcaa......................",
    "............c........aacbWWacWWbWWIIIIIIIIIaaaWWWaaadWWWWWWWWWWWcbWcaaWWcc......................",
    "............ct.......ccbWWccWWbbIIIIIIIIIIIIIWWWaaadWWWIIIIIIIIIWbbbcaWWWWb.....................",
    "............ctt......bbWWWWWbWbWWIbhfIIIIffIaWWaaadaWIIIIIIIIIIIIIbWbcWWWWWW....................",
    "............cttt....WWWWWWWbbWbWWWWhhfhIIefdWWaaadaaWIffIIIIfhhbIWWbWbbWWWWWW...................",
    "............ctttt..WaaaaWWbbWbWWWWWbhfeeeefdaaaadbcaadfhIIeffhhbWWWbbWbbWaaaaa..................",
    "...........cttttt.aa....WbbWbbWWWbWaacdddddaadddbbcaadfeeeeffhcbWbWWWWWbb.......................",
    "...........ctttttu.....WbbWWbWbWWbWaaaaaaaaddWbbbbWcaWcddddddcWbWWbWWWWWbW......................",
    "..........cttttttu.....bbWWWWWbWbbWWaaabbbdaaWWWWWWcaaaaaaaaaWWbbWbbWWWWWW......................",
    ".........ctttttttt....WWWWWWWbWWbWWWaaaaaaaaaaWWWWWacaabbbbaWWWWbWWbbWWaWWW.....................",
    "........cttttttttt...aWaaaWWbbWbbWWWWaaaaaaaaancnnnaaaaaaaaaWWWbWbWWbbW.aaa.....................",
    "........ctttttttttttaaa...aabWWbWbWWWWaaaaaaaaWnnnWaaaaaaaaWWWWbbWWWabb...aa....................",
    ".......cttttttttttttu....abbaaWWbbWWWWaaaaaaaWWWnWWaaaaaaaWWWWWWbWaaaaa.........................",
    "......ctttttttttttttu....abaaaaabWWWWWWWaaaaaWWWbWWaaaaaaWWWWWWWbbaaaaa.........................",
    ".....ctttttttttttuttu...aaaaaaabbaWWWWcWWaaaWcddbddcaaaWWccWWWaaabba.aaa........................",
    ".....ctttttttttttuuuu...aa...aabaaaabWcccWWWWWWWWWWWWWWWccWbaaaaaab...aa........................",
    "....cttttttttuuttuWuu..aa....abbaaaababbcdWWWWWWWWWWWWdccbabbaaaaab....aa.......................",
    "...ctttttttttuuuuuWWa..a....3abbbaaababbccddWWWWWWWWdddcbbaababbbaa.....a.......................",
    "....ctttuuttuuWWuuWWa......33bbb.aababaabcccdddWWWdddccbabaabab..bab333.........................",
    "....ctttuuttuuWWWWWWW....223bbb3..abbbbabaacccdddddcccababaabbb...ab3333........................",
    "....ctttuWWtuWWWWWWWW...2222bb333aabbbWaabaccccccccccaabaababbba..3b33333.......................",
    "....cttuuWWuuWWWWWWWWW..2222b33333abbaWWababccccccccbabbaWWbabaa.33b322334......................",
    "...WuttuuWWWuWWWWWWWWWa.2222223344bbbaaWaababbcccccbaabaaWaaabaa3333224224......................",
    "...uuutuWWWWWWWWWWWWWWa.2212242444bbaaaaaaaaabbcccbbabaaWaaaabaa33322442224.....................",
    "...uuWuuWWWWWWWWWWWWWWa.322122442.b..aaaWaaaabbbbbbaaaaaWaaaaba444224422224.....................",
    "..uuWWWuWWWWWWWWWWWWWWa..322122444....aaaaaaabbbbbbaaaaaaaaaaaa..2244221224.....................",
    ".WuuWWWWWWWWWWWWWWbbbbbWWW3211122442....aaaaaabbbbaaaaaWaaaaaa..24422211234.....................",
    ".uuWWWWWWWWWWWWbbbWWW333WWW32111224442...WaaaabbbbaaaaWWaaaaa.2244222112244.....................",
    ".uuWWWWWWWWWWbbWWWWWW33222223211112244422...aaaaaaaaaaaaaaa..22442211122342223..................",
    ".uWWWWWWWaWWWbWWWWWWWW3222222332111122444222..aaaaaaaaaaaa222444221112224422344.................",
    "..WWWWWWWaWWWbWWWWWWWW33222222433411112244444222222222222444422221112223422344WWWWW.............",
    "..WWWWWWaWWWbWWaWWWWWWW332222223444411111222444444444444442222211112223443344WWWWWWWW...........",
    "..WWWWWWaWbbWWaWWWWWaWW43322222233344411111122222222222222221111112223442444WWWWWWWWWW..........",
    "..WWWWWWabWWWaaWWWWWaWWW453222222234344411111111222222211111111112223442224WWWWWWWWWWW..........",
    ".WWWWWWWbWWWaaWWWWWaaWWWW355322222223433444111111111111111111122223344422244WWWWWWWaWWW.........",
    ".WWWWWWbWWWaaWWWWWWaWWWWWW35532222222234434444111111111111122444334445422242WWWWWWWaaWW.........",
    "WWWWWWWabWaaWWWWWWaaWWWWbb435533222222222243344444111122244443334444524212424WWWWWWWaWWWWW......",
    "WWWWWWWbWWaWWWWWWaaWWWWWbWW44355322222222222443334444444443334444345544112424WWWWWWWaaWWWW......",
    "aWWWWWbWWWWWWWWWaaWWWWWbbWWW5435533222222222222444333333344444334455242112422WWWWWWWWaaWWWW.....",
    ".WWWWWbWWWWWWWWaaWWWWWbbWWWWWW433553322222222222222444444433333455522421124224WWWWWWWWaaWWW.....",
    "..WWWbWWWWWaaWWWWWWWWbbWWWWWWWW44355533222222222222222222223344552224421124223WWWWWWWWWaWWW.....",
    "..WWbWWWWWWaWWWWWWWWbbWWWWWWWWbb5433555332222222222222222234455522224221124223WWWWWWWWWWWWW.....",
    "..WbWWWWWWaaWWWWWWaaWWWWWWWWWWbWWW4433555533222222222233555555W2222242111242234WWWWWWWWWWWWW....",
    "..WWbWWWWaaWWWWWWWaWWWWWWWaWWbbWWWW5443335555333333355555555WWW2222242111142233WWWWWWWWWWWWWWW..",
    "..WWbWWWaaWWWWWWWaWWWWWWWaaWbbWWWWWWW544333355555555544555WWWWW2222242111142223WWWWWWWWaWWWWWWW.",
    "..WWbWWaaWWWWWWWaaWWWWWWWaWbbWWWWWWWWWW54443333333344555.WWWWW22222442111142223WWWWWWWWaWWWWWWW.",
    "..WbWWWWWWWWWWWaaWWWWWWWaaWWWWWWWWWaWWWWW5544444444555.WWWWWWW222224221111422234WWWWaWWWaWWWWWW.",
    "...bWWWWWWWWWWaaWWWWWWWWaWWWWWWWWWWWaWWWWWWW55555555.WWWWWWWWW222224211111422234WWWWaaWWaaWWWWW.",
    "..WWWWWWWWWWWaaWWWWWWWaaWWWWWWWWWWWWaWWWWWWWWWWWWWWaWWWWWWWWWW222224211111422233WWWWWaWWWaaaWWW.",
    "..WWWWWWWWWWWWWWWWWWWaaWWWWWWWWWWWWWaaWWWWWWWWWWWWaaWWWWWWWWWW333334311111433333WWWWWaaWWWWaaWWW",
    ".WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWaaWWWWWWWWWWaaWWWWWWWWWWW4444444111114444434WWWWWaaWWWWWWWW",
]

# the eyes shut, as (row, first column, pixels)
BLINK = [
    (46, 34, "aaaaaaaaa"),
    (47, 32, "aaaaaaaaaaaaa"),
    (47, 55, "aaaaaaaaa"),
    (48, 32, "IWaaaaaaaaWa"),
    (48, 53, "aaaaaaaaaaaaa"),
    (49, 33, "IIIaaaaaaaI"),
    (49, 53, "aaaaaaaaaaaaI"),
    (50, 35, "IIIIIIII"),
    (50, 53, "IaaaaaaaaIII"),
    (51, 37, "bbbbba"),
    (51, 53, "aIIIIIIIII"),
    (52, 54, "aabbbbba"),
]

# the part around the head, as (first column, first row, size), for the card
HEAD = (11, 7, 72)
