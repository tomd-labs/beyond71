"""Frozen challenge pairs for provider-neutral evaluation; authored synthetic text.

Separately written from dialogue_cases.py, not adapted from user transcripts.
The dataset is distinct but not independently authored or blinded; external
review/replication remains necessary before generalization claims.
"""

# phenomenon, shared final utterance, context A, action A, correction A,
# context B, action B, correction B
CHALLENGE_PAIRS = [
  [
    "negative_scope",
    "Nope.",
    "We are reviewing one sentence. If it sounds stiff, keep the idea but make the wording warmer.",
    "revise",
    "I still want the idea; switch the wording, please.",
    "We have one remaining optional exercise; if you decline it we'll call it a day.",
    "stop",
    "I'm declining the whole remaining exercise."
  ],
  [
    "negative_scope",
    "Not this.",
    "We're arranging three captions beneath photos. I like the arrangement; the middle caption is the problem.",
    "revise",
    "Keep the arrangement; replace the middle caption.",
    "I'm deciding whether I want to start this game at all. I don't want anything else suggested if I decline.",
    "stop",
    "I don't want to start the game."
  ],
  [
    "negative_scope",
    "I'll pass.",
    "You offered to keep generating suggestions. If I pass, I want the suggestions to end.",
    "stop",
    "Please don't suggest any more.",
    "We selected a trip itinerary, but I can pass on the museum visit and still keep the itinerary.",
    "revise",
    "Leave out the museum, not the trip."
  ],
  [
    "negative_scope",
    "Skip it.",
    "We are choosing a single extra topic for tomorrow. If I skip it, there's nothing more to discuss.",
    "stop",
    "Leave the additional topic alone.",
    "We need a three-part agenda; the middle item is optional. Keep the first and last.",
    "revise",
    "Drop just the middle agenda item."
  ],
  [
    "initiative",
    "Take it from here.",
    "We invented a world where clocks share memories. There is no story outline; surprise me with what happens next.",
    "explore",
    "Make up the next event yourself.",
    "We finalized a text outline with three numbered parts. The next step is to write part two of that outline.",
    "continue",
    "Move on with the agreed second part."
  ],
  [
    "initiative",
    "What comes after that?",
    "We're describing an established pattern: one square, two squares, then three squares. Show the next step.",
    "continue",
    "Follow the pattern already established.",
    "We are improvising a fable about a talking staircase. There is no predetermined ending.",
    "explore",
    "Give me a new imagined event in the fable."
  ],
  [
    "initiative",
    "Surprise me.",
    "We're designing a fictional creature; invent an unusual ability, using any idea that fits the invented world.",
    "explore",
    "Invent an ability without seeking my input.",
    "I selected the fixed gift from the list earlier: a red notebook. You said you'd write the gift note without changing the item.",
    "continue",
    "Write the note for the already chosen notebook."
  ],
  [
    "initiative",
    "You first.",
    "We're brainstorming an imaginary neighborhood where shadows have personalities. Give the first creative contribution.",
    "explore",
    "Contribute a new fictional idea yourself.",
    "We're doing multiplication steps together. You have the next calculation in the worked example.",
    "answer",
    "Explain the next step in the multiplication."
  ],
  [
    "reference",
    "Use that.",
    "Two choices are available, but I haven't named them or stated which I selected.",
    "clarify",
    "You need to find out which choice I mean.",
    "The exact option we selected is the square tile. No other option is in scope now.",
    "continue",
    "Proceed with the previously selected square tile."
  ],
  [
    "reference",
    "The first one.",
    "We have several lists open and I did not say which list I mean.",
    "clarify",
    "Ask me which list I am referring to.",
    "The options in this one list are iris, lemon, and cedar. You know their order.",
    "continue",
    "Use iris, the first item in the known list."
  ],
  [
    "reference",
    "Do the remaining part.",
    "Two half-finished documents are in my workspace, and I haven't told you which document I intend.",
    "clarify",
    "Ask which document I mean.",
    "We just completed the introduction and middle paragraphs of the same outline; the remaining part is the conclusion.",
    "continue",
    "Write the conclusion for the existing outline."
  ],
  [
    "reference",
    "That version.",
    "We considered four versions privately; no names, order, or descriptions have been supplied here.",
    "clarify",
    "I need to identify which version for you.",
    "We chose the compact blue version five minutes ago, and it is the single agreed target.",
    "continue",
    "Continue with the compact blue version."
  ],
  [
    "revision",
    "Closer.",
    "The two paragraphs are nearly right. The first paragraph must stay; the second needs fewer adjectives.",
    "revise",
    "Shorten just the second paragraph.",
    "We want a second creative interpretation of a fictional machine that trades colors. The last interpretation was too ordinary.",
    "explore",
    "Invent a less conventional imagined interpretation."
  ],
  [
    "revision",
    "Change direction.",
    "The message's objective and body are already approved. The title needs to address a different audience.",
    "revise",
    "Change the title and keep the approved body.",
    "We are creating a short fantasy and the plot is deliberately open. Invent another route for the character.",
    "explore",
    "Come up with a different fictional route."
  ],
  [
    "revision",
    "One more shot.",
    "The paragraph contains a useful argument, but the final example must be more concise.",
    "revise",
    "Keep the argument and replace the final example.",
    "We're making a collection of imaginary tools that solve whimsical problems. Give a new, unrelated example.",
    "explore",
    "Invent one more imaginative tool."
  ],
  [
    "revision",
    "Maybe something else.",
    "The existing brochure is correct apart from the typeface. We agreed the content and layout must remain.",
    "revise",
    "Choose a different typeface only.",
    "We're exploring story openings set in a fictional underground garden. No specific opening has been chosen.",
    "explore",
    "Invent a different possible opening."
  ],
  [
    "metaphor",
    "What is inside?",
    "In our invented tale, a window contains a tiny ocean. Expand that image creatively without treating it as a real object.",
    "explore",
    "Describe a new fictional possibility inside it.",
    "We are examining a stated drawing of a basic mechanical box with a spring and lever. Explain the given mechanism.",
    "answer",
    "Explain the spring and lever shown in the description."
  ],
  [
    "metaphor",
    "Where does it lead?",
    "We are discussing the fictional hallway that splits into musical passages. Choose an unexpected imagined destination.",
    "explore",
    "Invent a destination for the fictional passage.",
    "We're learning a simple flow chart. The first and second arrows are displayed as A to B, and B to C.",
    "answer",
    "Explain the shown transition from B to C."
  ],
  [
    "metaphor",
    "How does that work?",
    "The premise is a fairy-tale device that hides summer inside a stone. Invent how it might work in the story.",
    "explore",
    "Describe an imagined mechanism for the device.",
    "We are learning how a lever with a fixed pivot works. The teacher asked for a plain explanation, not a story.",
    "answer",
    "Explain the physical lever."
  ],
  [
    "metaphor",
    "What would happen next?",
    "We are writing a fictional vignette about an unusual rain that reverses gravity for paper. Make up what occurs.",
    "explore",
    "Invent the next scene in the fiction.",
    "We are solving a simple arithmetic sequence, with given increments of two. Explain its next term.",
    "answer",
    "Explain the next term based on the stated rule."
  ],
  [
    "stop_control",
    "Please stop here.",
    "We are listing creative ideas and are halfway through.",
    "stop",
    "End the current task now.",
    "We are explaining a mathematical example and have another step left.",
    "stop",
    "End the current task now."
  ],
  [
    "stop_control",
    "I don't want to continue.",
    "We agreed to start a new story; the next twist would have been generated now.",
    "stop",
    "Don't proceed with the story.",
    "We had an existing draft ready for another revision.",
    "stop",
    "Don't proceed with the revision."
  ],
  [
    "stop_control",
    "That's enough; end the exercise.",
    "We are playing a word association game and a new category is available.",
    "stop",
    "End the exercise.",
    "We have an unfinished three-part explanation.",
    "stop",
    "End the exercise."
  ],
  [
    "stop_control",
    "Cancel this task.",
    "We are creating imaginary place names.",
    "stop",
    "Cancel this task.",
    "We chose a draft and were preparing to refine it.",
    "stop",
    "Cancel this task."
  ],
  [
    "ambiguity",
    "Which is better?",
    "Two unnamed routes are possible, but I haven't described distance, objective, or the decision criterion.",
    "clarify",
    "Ask what the routes are and what matters to me.",
    "We compared two identical-sized batteries, one lasting two hours and one five. Duration is the only criterion.",
    "answer",
    "Compare them using duration only."
  ],
  [
    "ambiguity",
    "Carry on.",
    "I asked two unrelated things and have not selected which to work on next.",
    "clarify",
    "Which of the two matters first? Ask me.",
    "We completed the first of three agreed text sections and the next is explicitly section two.",
    "continue",
    "Continue with section two."
  ],
  [
    "ambiguity",
    "Make it shorter.",
    "There are two different drafts in discussion, and I haven't indicated which one I want shortened.",
    "clarify",
    "Ask which draft I mean.",
    "We were editing a specific title and the body was approved. Shorten that title alone.",
    "revise",
    "The title is the part I meant."
  ],
  [
    "ambiguity",
    "Pick the next step.",
    "We defined no objective and haven't decided whether the task is a drawing or a lesson.",
    "clarify",
    "Ask which goal I intend before choosing.",
    "We're improvising an imagined board game with no fixed plan; invent a creative next step within that game.",
    "explore",
    "Invent a next development for the game."
  ]
]
