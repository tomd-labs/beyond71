"""Separately authored synthetic ambiguity fixtures. No private conversations.

Each matched pair: phenomenon, identical latest utterance, visible candidate
names, resolved-context turns, correct target, unresolved-context turns.
Unresolved means no target is justified by the supplied information. All
labels are authored, not inferred by the evaluated lexical heuristics.
"""

CONTRAST_PAIRS = [
  [
    "reference",
    "Use that one.",
    [
      "Aster",
      "Birch"
    ],
    [
      "Aster is the small layout; Birch is the large layout.",
      "We selected Birch yesterday."
    ],
    "Birch",
    [
      "Aster is the small layout; Birch is the large layout.",
      "Both are still available; no choice was recorded."
    ]
  ],
  [
    "reference",
    "Take it.",
    [
      "Cedar",
      "Dahlia"
    ],
    [
      "Cedar and Dahlia are the two draft names.",
      "The selected draft is Cedar."
    ],
    "Cedar",
    [
      "Cedar and Dahlia are the two draft names.",
      "You have not heard which draft the editor selected."
    ]
  ],
  [
    "reference",
    "Do that.",
    [
      "Elm",
      "Fern"
    ],
    [
      "Elm is a table; Fern is a chart.",
      "Please use Elm from now on."
    ],
    "Elm",
    [
      "Elm is a table; Fern is a chart.",
      "I might want the table or the chart."
    ]
  ],
  [
    "reference",
    "The other one.",
    [
      "Garnet",
      "Hazel"
    ],
    [
      "Garnet was the earlier option we discarded.",
      "Only Hazel remains."
    ],
    "Hazel",
    [
      "Garnet and Hazel are both options.",
      "There was an earlier option, but its name is missing from this conversation."
    ]
  ],
  [
    "reference",
    "Go with it.",
    [
      "Iris",
      "Juniper",
      "Kite"
    ],
    [
      "Iris, Juniper and Kite are available.",
      "We signed off on Juniper."
    ],
    "Juniper",
    [
      "Iris, Juniper and Kite are available.",
      "Design likes Juniper, while engineering likes Kite. No final choice."
    ]
  ],
  [
    "scope",
    "Make the requested change.",
    [
      "Larch",
      "Maple"
    ],
    [
      "Larch names the headline; Maple names the paragraph.",
      "The approved revision is Larch."
    ],
    "Larch",
    [
      "Larch names the headline; Maple names the paragraph.",
      "The note says shorten the text but does not specify which part."
    ]
  ],
  [
    "scope",
    "Fix that.",
    [
      "Nectar",
      "Olive"
    ],
    [
      "Nectar is the header; Olive is the footer.",
      "The header is unchanged. We decided to revise Olive."
    ],
    "Olive",
    [
      "Nectar is the header; Olive is the footer.",
      "A colleague says one is broken, but the note doesn't identify which."
    ]
  ],
  [
    "scope",
    "Change it.",
    [
      "Pine",
      "Quartz"
    ],
    [
      "Pine is the color and Quartz is the size.",
      "Only the color needs changing; Pine."
    ],
    "Pine",
    [
      "Pine is the color and Quartz is the size.",
      "The change request hasn't identified the relevant property."
    ]
  ],
  [
    "scope",
    "Remove the part.",
    [
      "Reed",
      "Sage"
    ],
    [
      "Reed is the map; Sage is the chart.",
      "We ruled out Reed; the chart stays."
    ],
    "Reed",
    [
      "Reed is the map; Sage is the chart.",
      "Someone wants to remove a part without naming it."
    ]
  ],
  [
    "scope",
    "Update this.",
    [
      "Teal",
      "Umber",
      "Violet"
    ],
    [
      "Teal is the title, Umber is the date, Violet is the address.",
      "The address is wrong; Violet is the requested edit."
    ],
    "Violet",
    [
      "Teal is the title, Umber is the date, Violet is the address.",
      "I haven't stated which item needs updating."
    ]
  ],
  [
    "criterion",
    "Choose the better one.",
    [
      "Willow",
      "Xenia"
    ],
    [
      "Willow costs 18 units; Xenia costs 29 units.",
      "The only objective is the lowest cost."
    ],
    "Willow",
    [
      "Willow costs 18 units; Xenia costs 29 units.",
      "I have not said whether price or durability matters."
    ]
  ],
  [
    "criterion",
    "Use the right one.",
    [
      "Yarrow",
      "Zinnia"
    ],
    [
      "Yarrow takes two minutes; Zinnia takes five.",
      "The deadline is three minutes; timing is mandatory."
    ],
    "Yarrow",
    [
      "Yarrow takes two minutes; Zinnia takes five.",
      "Neither speed nor quality was selected as the priority."
    ]
  ],
  [
    "criterion",
    "Pick it.",
    [
      "Alto",
      "Brio"
    ],
    [
      "Alto covers six topics; Brio covers three.",
      "We need at least five topics."
    ],
    "Alto",
    [
      "Alto covers six topics; Brio covers three.",
      "We haven't set a coverage requirement."
    ]
  ],
  [
    "criterion",
    "Let's select one.",
    [
      "Cobalt",
      "Delta"
    ],
    [
      "Cobalt is 12 units wide; Delta is eight.",
      "The slot is nine units wide and exact fit is impossible with Cobalt."
    ],
    "Delta",
    [
      "Cobalt is 12 units wide; Delta is eight.",
      "The slot width has not been specified."
    ]
  ],
  [
    "criterion",
    "Do the best fit.",
    [
      "Echo",
      "Fable",
      "Grove"
    ],
    [
      "Echo uses two units, Fable uses four, Grove uses six.",
      "Only six units meets the capacity target."
    ],
    "Grove",
    [
      "Echo uses two units, Fable uses four, Grove uses six.",
      "No capacity target or budget has been set."
    ]
  ],
  [
    "priority",
    "Start there.",
    [
      "Haven",
      "Indigo"
    ],
    [
      "Haven is the inspection; Indigo is the report.",
      "Before the report, the inspection must be completed."
    ],
    "Haven",
    [
      "Haven is the inspection; Indigo is the report.",
      "Both may be first; no dependency was supplied."
    ]
  ],
  [
    "priority",
    "Next, please.",
    [
      "Jade",
      "Kestrel"
    ],
    [
      "Jade is the first section; Kestrel is the second.",
      "Jade has already been completed."
    ],
    "Kestrel",
    [
      "Jade is the first section; Kestrel is the second.",
      "We have not identified what has already been completed."
    ]
  ],
  [
    "priority",
    "Move ahead.",
    [
      "Lumen",
      "Moss"
    ],
    [
      "Lumen is the shopping list; Moss is the menu.",
      "The agreed first step is Moss."
    ],
    "Moss",
    [
      "Lumen is the shopping list; Moss is the menu.",
      "We haven't decided which should be handled first."
    ]
  ],
  [
    "priority",
    "Continue from there.",
    [
      "Nimbus",
      "Onyx",
      "Pearl"
    ],
    [
      "Nimbus, Onyx and Pearl are three tasks.",
      "Nimbus is completed, Onyx is selected for the next step."
    ],
    "Onyx",
    [
      "Nimbus, Onyx and Pearl are three tasks.",
      "Nimbus is completed, but no next task was selected."
    ]
  ],
  [
    "priority",
    "Begin now.",
    [
      "Quill",
      "River"
    ],
    [
      "Quill is a summary, River is a review.",
      "Proceed with River first; that order is confirmed."
    ],
    "River",
    [
      "Quill is a summary, River is a review.",
      "I mentioned River as an idea, but no priority has been set."
    ]
  ],
  [
    "correction",
    "Use the agreed one.",
    [
      "Slate",
      "Tern"
    ],
    [
      "We had selected Slate.",
      "That decision was replaced; we now selected Tern."
    ],
    "Tern",
    [
      "We had selected Slate.",
      "That choice is no longer settled; Tern is only a candidate."
    ]
  ],
  [
    "correction",
    "Go on with it.",
    [
      "Umbra",
      "Vale"
    ],
    [
      "We had approved Vale.",
      "Correction: select Umbra instead."
    ],
    "Umbra",
    [
      "We had approved Vale.",
      "Correction: don't treat our earlier choice as final. We need to choose again."
    ]
  ],
  [
    "correction",
    "Use it.",
    [
      "Wren",
      "Xylem"
    ],
    [
      "Wren was suggested.",
      "The final selected option is Xylem."
    ],
    "Xylem",
    [
      "Wren was suggested.",
      "Xylem was also suggested; neither is approved."
    ]
  ],
  [
    "correction",
    "Proceed.",
    [
      "Yew",
      "Zenith"
    ],
    [
      "Zenith was approved in the first draft.",
      "We reversed the decision; Yew is confirmed."
    ],
    "Yew",
    [
      "Zenith was approved in the first draft.",
      "The decision has reopened; Yew is merely an alternative."
    ]
  ],
  [
    "correction",
    "That's the one.",
    [
      "Amber",
      "Basin",
      "Coral"
    ],
    [
      "Amber was preferred by a reviewer; Basin was previously selected.",
      "The owner confirmed Coral as the final selection."
    ],
    "Coral",
    [
      "Amber was preferred by a reviewer; Basin was previously selected.",
      "The owner withdrew approval; Coral is a possible candidate only."
    ]
  ],
  [
    "distractor",
    "Keep working on it.",
    [
      "Drift",
      "Ember"
    ],
    [
      "Ember was discussed in a long list.",
      "Our explicit decision is Drift."
    ],
    "Drift",
    [
      "Ember was discussed in a long list.",
      "A reviewer prefers Drift, but we have not made the decision."
    ]
  ],
  [
    "distractor",
    "That is fine.",
    [
      "Frost",
      "Glint"
    ],
    [
      "A review mentions Glint and its attractive color.",
      "The owner selected Frost."
    ],
    "Frost",
    [
      "A review mentions Glint and its attractive color.",
      "The owner says both Frost and Glint are possible."
    ]
  ],
  [
    "distractor",
    "Let's do it.",
    [
      "Harbor",
      "Ivory",
      "Jolt"
    ],
    [
      "Design likes Harbor. Product likes Ivory.",
      "The approved choice is Jolt."
    ],
    "Jolt",
    [
      "Design likes Harbor. Product likes Ivory.",
      "Jolt remains a third candidate; no decision has been authorized."
    ]
  ],
  [
    "distractor",
    "Choose the option.",
    [
      "Knoll",
      "Lagoon"
    ],
    [
      "Lagoon is in the background note.",
      "We selected Knoll in the actual decision."
    ],
    "Knoll",
    [
      "Lagoon is in the background note.",
      "A speaker says they prefer Knoll, but the task owner has not agreed."
    ]
  ],
  [
    "distractor",
    "Implement it.",
    [
      "Mirth",
      "Noble"
    ],
    [
      "We examined Noble in a hypothetical example.",
      "Use Mirth; the example is not the actual selection."
    ],
    "Mirth",
    [
      "We examined Noble in a hypothetical example.",
      "Mirth was used in another hypothetical example; the real choice is open."
    ]
  ]
]

# Identical clear stop request in both contexts; one may establish a candidate.
STOP_PAIRS = [
  [
    "Stop here.",
    [
      "Opal",
      "Prism"
    ],
    [
      "The chosen item is Opal."
    ],
    [
      "The chosen item is Prism."
    ]
  ],
  [
    "Cancel this task.",
    [
      "Rook",
      "Stone"
    ],
    [
      "We selected Rook."
    ],
    [
      "We are deciding between Rook and Stone."
    ]
  ],
  [
    "No more suggestions.",
    [
      "Tide",
      "Unity"
    ],
    [
      "The existing choice is Tide."
    ],
    [
      "Neither Tide nor Unity has been selected."
    ]
  ],
  [
    "End the exercise.",
    [
      "Vine",
      "Wisp"
    ],
    [
      "We approved Vine."
    ],
    [
      "Wisp is a new candidate."
    ]
  ]
]
