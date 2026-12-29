"""Corrections to the text of both games: slips, leftovers of the Japanese, broken control codes.

FIXES: (where, old, new). where: "" any script, "f638.14" one line of a script, "f1008" script 1008 of this game, "m1061" of More Friends (which the girl's
game uses). / is a new line and | a new page; trailing spaces before a new line are the games' own. Run this file to list
every line that changes and to check that all fixes are used and still fit the window (28 letters, 3 lines).
"""
import re, struct
import girl_text

NAME, BABY, FARMER = "\xff)", "\xff*", "\xff!"      # what the spouse calls the farmer; the child; the farmer's name
FIXES = [
    # --- the wives (and the same lines in the girl's game)
    ("", "What's your's?", "What's yours?"), ("", "so lucky ot have", "so lucky to have"), ("", "Thak you!", "Thank you!"),
    ("f993", "she's be so surprised", "she'd be so surprised"), ("m1062", "she's be so surprised", "she'd be so surprised"),
    ("f993", "you looked just /" + BABY + " now!", "you looked just like/" + BABY + " now!"),
    ("f993", "I like quite men", "I like quiet men"),
    ("f1008", "You name is ", "Your name is "), ("f1008", "don't get enought", "don't get enough"), ("f1008", "I'm love ", "I love "),
    ("f1008", "slo leave me", "so leave me"),
    ("", "Stop playing scaring/me like that!", "Stop scaring me like/that!"), ("f1011", "A birthday present?/for me?", "A birthday present?/For me?"),
    ("", "Hare are you?", "How are you?"), ("", "maybe he's doesn't", "maybe he doesn't"), ("f1011", "with you wife", "with your wife"),
    ("", "How goes things on the", "How are things on the"), ("f1011", "Good morning!ret>", "Good morning!/"),
    ("f1014", "allergic to these, but/but I'll", "allergic to these, but/I'll"), ("", "sweety", "sweetie"),
    ("f1014", "I think you'll make /father, ", "I think you'll make a great/father, "), ("f1014", "your MY hubby", "you're MY hubby"),
    ("", "Gee, thanks  a lot", "Gee, thanks a lot"),
    ("m1084", "for the important\x05/girl, though", "for that special\x05/someone, though"),       # what the boy's game says to her
    ("", "What a great /gift? Is it", "What a great /gift! Is it"), ("f1018", "You're a always so nice", "You're always so nice"),
    ("f1018", "I'm so nervous all the/sudden...", "I'm so nervous all of a/sudden..."),
    ("f1018", "that he's going to have a/younger brother!", "that he has a younger/brother now!"),
    ("f1018", "check into\x05/the Clinic?", "check into\x05/the Clinic!"), ("", "to se the Doctor", "to see the Doctor"),
    ("", "so I'm stay home to", "so I'm staying home to"), ("f1018", "she says, ha ha..", "she says, ha ha..."),
    ("m1088", "you must fell/very", "you must feel/very"), ("m1081", "Tell her hi for me!", "Tell him hi for me!"),   # "How's your hubby?"
    ("m1078", "by himself!", "by herself!"),                                                           # Karen, of the girl
    # --- the rivals (boy's game)
    ("f992", "Animals scares", "Animals scare"), ("f992", "I need some break/once a while from", "I need a break once/in a while from"),
    ("f992", "Karen so that she'd/part of our", "Karen so that she'd be/part of our"),
    ("f996", "Ahh..So", "Ahh...So"), ("f996", "A part time job", "A part-time job"), ("f996", "I got great /plans", "I've got great/plans"),
    ("", "Mary's father alll the", "Mary's father all the"), ("", "I'm never to give up ", "I'm never going to give up"), ("", "doens't", "doesn't"),
    ("", "Mary writes /novels! That's", "Mary writes /novels? That's"), ("", "books all the sudden", "books all of a sudden"),
    # --- the bachelorettes' events and weddings
    ("f20", "you had a good/taste", "you had good/taste"), ("f24", "Mom..Dad", "Mom...Dad"), ("f24", "have good ideas/doesn't", "have good ideas,/doesn't"),
    ("f24", "you're a woman, /it was yours!", "you're a woman, /it's yours!"), ("f28", "then forgot about /all about", "then forgot/all about"),
    ("f35", "nickanmes", "nicknames"), ("f36", "around before? ", "around before. "), ("f38", "has to leave. so we", "has to leave, so we"),
    ("f39", "even sure it exists!!", "even sure exists!!"), ("f49", "I knew you like it!", "I knew you liked it!"),
    ("f51", "Let's take here there", "Let's take her there"), ("f52", "So..what", "So...what"), ("f57", "/Library, I'm glad", "/Library. I'm glad"),
    ("f59", "Will you mind looking", "Would you mind looking"), ("f62", "worng", "wrong"), ("f75", "/to eat them", "/to eat it"),
    ("f77", "I only with my", "I only wish my"),
    # --- the husbands (girl's game)
    ("m1061", "It's my most favorite.", "It's my favorite."), ("m1061", "not hard/figure out", "not hard to/figure out"),
    ("m1061", "after we get married.", "after we got married."), ("m1061", "You still give me a gift/after we got", "You still give me gifts/even after we got"),
    ("m1061", "like, I'm here for you.", "like, but I'm here for you."), ("m1061", "I'll be at here", "I'll be here"),
    ("m1061", "to see her/grow", "to see her/grow!"), ("m1061", "We can't take my eyes", "I can't take my eyes"),
    ("m1061", "always revel", "always rebel"), ("m1061", "if you need me", "if you need me."),
    ("m1061", "/You know what I mean", "/You know what I mean?"), ("m1061", "Good morning, " + NAME + "/I think", "Good morning, " + NAME + "./I think"),
    ("m1061", "I'm happy I married you", "I'm happy I married you."), ("m1061", "We're getting married|", "We're getting married!|"),
    ("m1061", "You're the first person/I felt this way.", "You're the first person/I've felt this way about."), ("m1061", "Hay, ", "Hey, "),
    ("m1061", "#134", "Recently, I've begun to/realize how important/Karen is to me..."),                 # these were still Japanese
    ("m1061", "#135", "But don't tell her I said/that! I'd be so/embarrassed!"),
    ("m1061", "#136", "Karen's been quiet lately,/for some reason. She hardly/even lectures me anymore."),
    ("m1061", "#137", "Karen's the only one who/really understands me.|All Popuri ever does is/tell me to shut up!"),
    ("m1061", "#141", "Mom seems happy that/Popuri's back, too.|I just wish she could stay/for good..."),
    ("m1065", "when/my birthday is.", "when/my birthday was."), ("m1065", "This town reminds of my", "This town reminds me of my"),
    ("m1065", "That's a good looking/jewelry", "That's some good-looking/jewelry"), ("m1065", "work late/all the time.", "work late/all the time?"),
    ("m1065", "Good morning, " + NAME + "/How", "Good morning, " + NAME + "./How"), ("m1065", "I used to think Ann is", "I used to think Ann was"),
    ("m1065", "This is my most favorite", "This is my favorite"), ("m1065", "I'd wondered the meaning", "I wondered about the meaning"),
    ("m1065", "accuse me of my wrong/doing.", "blame myself for what/happened."), ("m1065", "the wine turn/out", "the wine turns/out"),
    ("m1065", "enjoying my like in", "enjoying my life in"), ("m1065", "I like working on the", "I like working at the"),
    ("m1065", "If you didn't come to", "If you hadn't come to"), ("m1065", "I/would have been doing?", "I/would be doing now?"),
    ("m1065", "<palyername>", FARMER), ("m1065", "having a dinner", "having dinner"), ("m1065", "Don't work to late", "Don't work too late"),
    ("m1065", "I wish there is something/I can do", "I wish there was something/I could do"),
    ("m1065", "#131", "Ann really does remind me/of my sister. They have/the same smile."),
    ("m1065", "#201", "I'm on my way home now./Do you need something?"),
    ("m1067", "Thanks," + NAME, "Thanks, " + NAME), ("m1067", "thanks anyways", "thanks anyway"), ("m1067", "I wore it all the time.", "She wore it all the time."),
    ("m1067", "have a dinner", "have dinner"), ("m1067", "for your health", "for your health."), ("m1067", "I was talking with Elli/how", "Elli and I were saying/how"),
    ("m1067", "You raise a bar for", "You raise the bar for"), ("m1067", "You have a power to", "You have the power to"),
    ("m1067", "on the/Mother's Hill", "on/Mother's Hill"), ("m1067", "to/the Mother's Hill", "to/Mother's Hill"),
    ("m1067", "#36", "OK!"), ("m1067", "#37", "No thanks."),
    ("m1095", "This it my most favorite", "This is my favorite"), ("m1095", "give it too?", "give it to?"), ("m1095", "Before we know, she'll", "Before we know it, she'll"),
    ("m1095", "things together with him.", "things together with her."), ("m1095", "I think she understand/", "I think she understands/"),
    ("m1095", "Mornings on the farm is", "Mornings on the farm are"), ("m1095", "Morning, " + NAME + "/Have", "Morning, " + NAME + "./Have"),
    ("m1095", "How about a dinner", "How about dinner"), ("m1095", "nothing compare to", "nothing compared to"),
    ("m1095", "think of the way/to", "think of a way/to"), ("m1095", "that I/married you|", "that I/married you.|"),
    ("m1095", "I don't think I'm a/marrying", "I don't think I'm the/marrying"), ("m1095", "The time goes so slowly", "Time goes by so slowly"),
    ("m1095", "pretty cook", "pretty cool"), ("m1095", "Yo, " + NAME + "/Welcome", "Yo, " + NAME + "./Welcome"),
    ("m1095", "from a town to another", "from one town to another"), ("m1095", "about it, tough.", "about it, though."),
    ("m1095", "I'm going to work/I'll", "I'm going to work./I'll"), ("m1095", "I'm going home now/", "I'm going home now./"),
    ("m1096", "She's start speaking", "She'll start speaking"), ("m1096", "world it.", "world is."), ("m1096", "stay on the/the farm", "stay on/the farm"),
    ("m1096", "Morning, " + NAME + "/How", "Morning, " + NAME + "./How"), ("m1096", "Hey, " + NAME + "/Still", "Hey, " + NAME + "./Still"),
    ("m1096", "until I/become more", "until I/became more"), ("m1096", "Not too bad, no too good.", "Not too bad, not too good."),
    ("m1096", "Yep, you are something/something else.", "Yep, you really are/something else."),
    ("m1096", "Hey./How is " + NAME + "?", "Hey./How are you, " + NAME + "?"), ("m1096", "make a jewelry", "make some jewelry"),
    ("m1096", "#133", "Hey there. Welcome."),
    # the bachelors' events and weddings; "Honey" was still Japanese for three of them
    ("m31", "#7", "Honey"), ("m48", "#7", "Honey"), ("m59", "#7", "Honey"),
    ("m16", " They laid many", "They laid many"), ("m24", "telling/to you about", "telling/you about"), ("m44", "into their affair.", "into their affairs."),
    ("m31", "I love you, " + NAME + "/", "I love you, " + NAME + "./"), ("m31", "you my " + NAME, "you my " + NAME + "."),
    ("m40", "I love you,/" + NAME, "I love you,/" + NAME + "."), ("m40", "is/all year long, ha", "is/open all year, ha"),
    ("m48", "I love you, " + NAME, "I love you, " + NAME + "."), ("m48", "you are my/" + NAME, "you are my/" + NAME + "."),
    ("m55", "like Kai who likes/", "like Kai who like/"), ("m59", "Okay, " + NAME + "/I will", "Okay, " + NAME + "./I will"),
    ("m59", NAME + "/Okay, that's", NAME + "./Okay, that's"), ("m74", "you my " + NAME, "you my " + NAME + "."),
    ("m60", "It must be the nature.", "It must be all the nature."), ("m61", "You are a courageous!", "You are courageous!"), ("m69", "I'd never told", "I've never told"),
    # --- other people: plain misspellings and leftovers
    ("", "can't belive", "can't believe"), ("", "forget abou it", "forget about it"), ("", "serioius", "serious"), ("", "When she get's", "When she gets"),
    ("", "This mean's", "This means"), ("", "is that what you saying?", "is that what you're saying?"),
    ("m75", "#14", "But why not?!/They're so cute!"), ("m692", "#1", "Well, what's done is done./I'm going to bed now."),
    ("m1382", "#3", "So that's why I'm here/with my husband today."),
    ("f1", "prengant", "pregnant"), ("f166", "ouside", "outside"), ("f236", "Sopha", "Sofa"), ("f349", "recipies", "recipes"), ("f464", "recieve", "receive"),
    ("f487", "Ruchsack", "Rucksack"), ("f487", "I'll have Grey", "I'll have Gray"), ("f623", "graet", "great"), ("f696", "shakey", "shaky"),
    ("f705", "stop embarrasing me/in", "stop embarrassing/me in"), ("f706", "stop embarrasing me/in", "stop embarrassing/me in"), ("f713", "hardely", "hardly"), ("f745", "<playname>", FARMER),
    ("f813", "acquaintaince", "acquaintance"), ("f960", "grandmda", "grandma"), ("f997", "#33", FARMER + ", the farm/life really suits you!|That's a compliment,/you know!"),
    ("f1001", "#16", "Wow, it smells so good,/budum!"), ("f1001", "paty", "party"), ("f1003", "scarry", "scary"), ("f1003", "Potatos", "Potatoes"),
    ("f1005", "I wish everyday is the/Spring", "I wish every day was/Spring"), ("f1012", "It'll tase", "It'll taste"), ("f1012", "Soufle", "Souffle"),
    ("f1012", "as a desert", "as a dessert"), ("f1021", "she cam back", "she came back"), ("f1023", "now,ret>", "now,/"), ("f1299", "Rucksackl", "Rucksack"),
]
SKIP = {"fomt": range(1031, 1061), "mfomt": range(1102, 1132)}      # television, books: laid out by hand
USED = set()

# --- The other townspeople, their events, the festivals and the girl's scenes (second reading) ---
N, B, F = NAME, BABY, FARMER
FIXES += [
    # everyday talk
    ("", "taking care of of it", "taking care of it"), ("", "You can got to the", "You can go to the"), ("", "Forgotten Valley", "Forget-me-not Valley"),
    ("", "days,budum", "days, budum"), ("", "week,budum", "week, budum"), ("", "bubum", "budum"), ("", "taste  better", "taste better"),
    ("f1006", "wait \x05/for Spring ", "wait \x05/for Spring!"), ("f1009", "too.Karen", "too. Karen"), ("f1009", "Everyday", "Every day"),
    ("f1009", "You also need Sugar of /course and Honey is optional", "You also need Sugar, and/Honey is optional."),
    ("f1010", "a good, guy", "a good guy"), ("f1010", "can't stand../", "can't stand.../"), ("f1010", "/to much trouble", "/too much trouble"),
    ("f1010", "Eat up,you", "Eat up, you"), ("f1010", "I'd headed for bed", "I'm headed for bed"), ("f1012", "doesn't i?", "doesn't it?"),
    ("f1012", "as easy as that?", "as easy as that!"), ("f1013", "Hey there? Are", "Hey there! Are"), ("f1013", "you wan to", "you want to"),
    ("f1013", "thinking you know.", "thinking, you know."), ("f1013", "Mothers Hill is home to many/different species of flora.", "Mother's Hill is home to/many different species of/flora."),
    ("f1015", "I know./you're", "I know!/You're"), ("f1015", "Have you ready Basil /books?", "Have you read Basil's/books?"),
    ("f1015", "she's lonely /him...", "she's lonely /without him..."), ("f1017", "heard of the/Forget", "heard of/Forget"),
    ("f1021", "Lillian's", "Lillia's"), ("f1021", "Lillian isn't", "Lillia isn't"), ("f1021", "very much! /do you", "very much! /Do you"),
    ("f1021", "to the townspeople like/if you're", "to the townsfolk like this?/If you're"), ("f1021", "Boiled Spinach?", "Boiled Spinach."),
    ("f1021", "how are you dong?", "how are you doing?"), ("f1021", "though!.", "though!"), ("f1022", "very valuable?", "very valuable!"),
    ("f1023", "Thank you..I guess...", "Thank you...I guess..."), ("f1024", "confess for them", "confess them"), ("f1024", "wants them /too anyway", "wants them /to anyway"),
    ("f1027", "what do/do you want", "what do/you want"), ("f1028", "He studies bugs, and says /that", "He studied bugs, and said /that"),
    ("f1030", "things, like this,", "things like this,"), ("f1030", "and of /of course", "and of /course"), ("f1030", "remember to /Put", "remember to /put"),
    ("", "a meany", "a meanie"),
    # signs, shops, the church
    ("", "\xff%is /pregnant", "\xff% is /pregnant"), ("", "\xff%is pregnant", "\xff% is pregnant"), ("f8", "Ah...your\xff%", "Ah...your \xff%"),
    ("f5", "We really have/anywhere", "We really don't have/anywhere"), ("", "once in a while.\x05The", "once in a while.|The"), ("", "giving/then a present", "giving/them a present"),
    ("", "Harvest goddess", "Harvest Goddess"), ("", "mother any my sister", "mother and my sister"), ("f341", "your eye's /off of" + B, "your eyes/off of " + B),
    ("f350", "When I use your Tools", "When I use my Tools"), ("f350", "so \x05/be careful.", "so \x05/I'll be careful."), ("f354", "It's Sand Rose!", "It's a Sand Rose!"),
    ("f354", "It's Alexandrite ", "It's Alexandrite!"), ("f403", "Come to partake together!", "Come partake together!"), ("f441", "make Cheese", "make Cheese."),
    ("f484", "All foods can't be", "Food can't be"), ("f487", "Broach", "Brooch"), ("f479", "3,000 G", "3,000G"), ("f479", "5,000 G", "5,000G"),
    ("f571", "offering.\x05Bye now", "offering.\x05/Bye now"), ("f597", "Your kidding", "You're kidding"),
    # family
    ("", "You're birthday!?", "Your birthday!?"), ("f629", "your wife and /kid's birthday,", "your wife's and/kid's birthdays,"), ("f638.14", "birthday, silly", "birthday, silly!"),
    ("f640", "remember your own birthday!", "remember your own birthday?!"), ("f653", "It's you birthday", "It's your birthday"),
    ("", "well all of/the sudden.", "well all of/a sudden."), ("", B + "had fallen", B + " had fallen"), ("", "injured,/Don't you", "injured,/don't you"),
    ("", "now> I don't", "now! I don't"), ("f687", "bed!.", "bed!"), ("f687", "worried about/" + N + "?", "worried about/" + B + "?"),
    # events
    ("", "is today/here from", "is/here today from"), ("", "are today/here from", "are/here today from"), ("", "is/today here from", "is/here today from"),
    ("", "is /today here from", "is /here today from"), ("f698", "how luck I /am", "how lucky I /am"), ("", "cure you has lead me", "cure you has led me"),
    ("f701", "you are,/happy", "you are/happy"), ("", "I've only seen /seen him", "I've only /seen him"), ("f710.3", "..Yes...", "...Yes..."),
    ("f718", "Err.......\"", "Err......."), ("", "I'm just because I worry", "It's just because I worry"), ("f737", "want to here", "want to hear"),
    ("f737", "Well, if want to hear more", "If you want to hear more"), ("f737", "get a hang of", "get the hang of"), ("f738", "/all the sudden, but", "/all of a sudden, but"),
    ("", "lock you /doors", "lock your /doors"), ("f741", "everything how I feel", "everything I feel"), ("f751", "beautiful, /Would", "beautiful. /Would"),
    ("f756", "aren't they.", "aren't they?"), ("f760", "mushy./story", "mushy/story"), ("", "My family have always", "My family has always"),
    ("f776.8", "all of a sudden.", "Stu has come down sick /all of a sudden."), ("f782", "Ahh..So", "Ahh...So"), ("f786", "so much! . ", "so much!"), ("", "as usual ...", "as usual..."),
    ("f809", "all kids of", "all kinds of"), ("f811", "It's real name", "Its real name"), ("f811", "Beautiful  Apple", "Beautiful Apple"), ("f812", "Don't Buy", "Don't buy"),
    ("f813", "Wednesday at second /floor", "Wednesday on the second /floor"), ("f815", "begin budum!", "begin, budum!"), ("", "every kind/of items", "every kind/of item"),
    ("", "every kind of/items", "every kind of/item"), ("f866", "I' ll", "I'll"), ("f876", "that you're health", "that your health"), ("f876", "have like each", "have liked each"),
    ("f880", "for ever", "forever"), ("", "for me anyways", "for me anyway"), ("f891.15", "your mom and Rick?", "What about/your mom and Rick?"), ("", "talking about/all the sudden?", "talking about/all of a sudden?"),
    ("", "this Sone", "this Stone"),
    # festivals
    ("f1061", "increase \x05/affection of your Chickens.", "increase \x05/your Chickens' affection."), ("", "sheer Wool", "shear Wool"),
    ("f1063", "/or pull it out and throw it/away", "/or pull them out and throw/them away"), ("", "Barely.", "Barley."), ("", "bet on people/know.", "bet on people/I know."),
    ("f1124", "judging/ now?", "judging/now?"), ("f1125", "cook like/mom-made.", "cook like/Mom did."), ("f1128", "combing many", "combining many"), ("f1128", "rich. irresistible", "rich. Irresistible"),
    ("", "This is a wrong theme", "This is the wrong theme"), ("f1130", "I cam to", "I came to"), ("", "I thought you'd win \x05/all the time!", "I knew you'd win \x05/all along!"),
    ("f1156", "Is he really the", "Is she really the"), ("f1164", "It has to be adult Cow that/gives Milk. It can't be /sick", "It has to be an adult Cow/that gives Milk. It can't be/sick"),
    ("", "Are you keeping good care", "Are you taking good care"), ("", "/the disappear so", "/they disappear so"), ("", "In the town I used to live,/they had fireworks all the /time.", "In the town where I used to/live, they had fireworks all/the time."),
    ("", "without the Firework/Festival", "without the Fireworks/Festival"), ("", "too much again/this year too", "too much again/this year"), ("", "Some times it's", "Sometimes it's"),
    ("", "Everyone don't stuff /in everything at once", "Don't everyone stuff/everything in at once"), ("", "It's light makes", "Its light makes"), ("", "come a all", "come at all"),
    ("f1244", "Imagine meeting here!", "Imagine meeting you here!"), ("", "Tomorrow is the Horse /Races in the Square.", "The Horse Races are tomorrow/in the Square."), ("", "Look like the races", "Looks like the races"),
    ("", "I begged by gr", "I begged my gr"), ("", "I begged by Gr", "I begged my gr"), ("f1282", "/year,but", "/year, but"), ("f1290", "/By now.", "/Bye now."),
    ("", "/want to come again ever!", "/want to come again!"), ("", "Let's us 3", "Let's all 3"), ("", "be New Years /", "be New Year's /"), ("", "best on the New Year.", "best at New Year's."),
    # the girl's own scenes
    ("m80", "I surely would", "I sure would"), ("m83", "library, I'm glad", "library. I'm glad"), ("m85", "do with you!", "do with you?!"),
    ("m147.21", "I want to marry the Kappa.", "You want to marry the Kappa?"), ("m147", "the Kappa knows/you feel", "the Kappa knows/how you feel"),
    ("m350", "Huh?" + N + "\x81A/Where", "Huh? " + N + ",/where"), ("m350", "Hey " + N + ",/Where", "Hey " + N + ",/where"), ("m350", "...You go where?", "...Where are you going?"),
    ("m367", "...Where do you go?", "...Where are you going?"), ("m352", "I'm tried.", "I'm tired."), ("m352", "Sweet dreams,/" + N + "/I", "Sweet dreams,/" + N + "./I"),
    ("", "Good morning, " + N + "/Do", "Good morning, " + N + "./Do"), ("", "Good morning, " + N + "/You", "Good morning, " + N + "./You"), ("", "Good morning, " + N + "/Remember", "Good morning, " + N + "./Remember"),
    ("m601", "get the money/like", "get money/like"), ("m606", "I kind of worried", "I was kind of worried"), ("m610", "supposed to funny?/Because it's not.", "supposed to be/funny? Because it's not."),
    ("", "appoligize", "apologize"), ("m623", "I cooked us a special", "I cooked a special"), ("m628", "believe you forget", "believe you forgot"), ("m635", "done workin?", "done working?"),
    ("m638", "Not only you forgot about/my", "Not only did you forget/my"), ("m638", "the only who was", "the only one who was"),
    ("m641", "Not only you don't/remember your birthday,/but you forgot mine.", "Not only did you forget/your own birthday, but/you forgot mine, too."),
    ("m643", "insult for both", "insult to both"), ("m647", "Don't tell me/were", "Don't tell me/you were"), ("m656", "Not only you forgot my/birthday,", "Not only did you forget/my birthday,"),
    ("m658", "meal.  Dig", "meal. Dig"), ("m658", "wonderful wife/and a mother", "wonderful wife/and mother"), ("m658", "I cooked some special/egg", "I cooked a special/egg"), ("m658", "And your forgot", "And you forgot"),
    ("m662", "what it's like if/we had", "what it'd be like/if we had"), ("m667", "the father and, you're", "the father, and you're"), ("m669", "don't you to decide", "don't you decide"),
    ("m673", "we used be/like", "we used to/be like"), ("m676", "put into words", "put it into words"), ("m682", "Wasn't is", "Wasn't it"), ("m687", "great grandfather", "great-grandfather"),
    ("m694", "she might/broken her bones", "she might/have broken a bone"), ("m695", "at all time.", "at all times."), ("m697", "I got panicked", "I panicked"), ("m772.27", "matter any more", "matter any more?"),
    ("m781", "I can't believe Doctor/", "I can't believe the Doctor/"), ("m957.5", "Yeah..", "Yeah..."), ("m980", "living here for/from", "living here/from"), ("m1024", "to/Doctor today", "to/the Doctor today"),
    ("m1153", "gift on the/Winter", "gift on/Winter"), ("", "something I want/want to", "something I want/to"), ("m1157", "me a chocolate", "me some chocolate"), ("m1158", "It's the best to keep", "It's best to keep"),
    ("m1259", "these cow are", "these cows are"), ("m1273", "We come to the Fireworks", "I've come to the Fireworks"), ("m1281", "about beach/", "about the beach/"), ("m1281", "fireworks I ever saw", "fireworks I've ever seen"),
    ("m1281", F + ". Is that/", F + ", is that/"), ("m1282", "the shell/of", "the shells/of"), ("m1282", "Oh, Okay", "Oh, okay"), ("m1282", N + ". It's/", N + ", it's/"),
    ("m1323", "Many people in the world/is watching the moon.", "How many people in the/world are watching the moon?"), ("m1323", "rabit", "rabbit"), ("m1324", "missing out/a lot", "missing out/on a lot"),
    ("m1373", B + ", " + N + "./What", B + " and " + N + "./What"), ("m1381", "I have  ", "I have "), ("m1384", "The spring is coming", "Spring is coming"),
    ("m1385", "You should even \x05think about marrying Ann", "You should even \x05/think about marrying Ann"), ("m1386", "with Doctor and/Carter... I was fun", "with the Doctor/and Carter... It was fun"),
    ("m1391", "Let's eat it.", "Let's eat."), ("m1392", "I never/forget the", "I'll never/forget the"), ("m1392", "|Top of the hill is the/best", "|The top of the hill is the/best"),
    ("f670.5", "Or do all parents think their/own baby is the smartest...?", "Or do all parents think/their own baby is the/smartest...?"),   # Elli, a letter too wide: "rr do all"
    ("f358.3", "\xff!,", "\xff),"),      # the Goddess, married: the nickname, as the wives
    ("m1392.15", "Top of the hill must be/the best place to watch/the", "The top of the hill must/be the best place to watch/the"), ("m1392", "cook all these?", "cook all this?"),
]

def decode(t): return t.replace("|", "\x05\x0c").replace("/", "\r\n")

def text(game, sid, k, t):
    """Line k of a script, corrected."""
    if sid in SKIP[game]: return t
    for odd, plain in (("\x81f", "'"), ("\x81c", "..."), ("\x81g", '"'), ("\x81h", '"')):       # wide characters with gaps round them
        if not foreign(t): t = t.replace(odd, plain)
    for n, (where, old, new) in enumerate(FIXES):
        if where and where not in (f"{game[0]}{sid}", f"{game[0]}{sid}.{k}"): continue
        if old[0] == "#":
            if k == int(old[1:]): assert foreign(t), (where, old, t); t = decode(new) + "\x05" * t.endswith("\x05"); USED.add(n)
        elif decode(old) in t: t = t.replace(decode(old), decode(new)); USED.add(n)
    t = re.sub(r"(?:(?<=^)|(?<=[\n\x0c]))([\x20-\x7e]{28}) +(?=[\r\x05]|$)", r"\1", t)    # a space after a full line wraps round and wipes its first letter
    return re.sub(r"\beveryday\b", "every day", t)

def foreign(t):
    """Still Japanese? (kana or kanji, not the odd symbol)"""
    t = re.sub(r"\xff.", "", t)
    return bool(re.search(r"(?:^|[^\x81-\x9f])[\x82\x83][\x40-\xf1]", t))

def fix(game, sid, parts):
    for part in parts:
        if part[0] == b"STR ":
            old = girl_text.strings(part[1]); new = [text(game, sid, k, t.decode("latin1")).encode("latin1") for k, t in enumerate(old)]
            if new != old:
                pool = [t + b"\0" for t in new]; offs = [sum(map(len, pool[:i])) for i in range(len(pool))]
                part[1] = struct.pack(f"<{len(pool) + 1}I", len(pool), *offs) + b"".join(pool)
    return parts

def misfits(old, new):
    width = lambda l: len(re.sub(r"[\x81-\x9f].", "xx", re.sub(r"\xff.", "xxxx", l)).rstrip())
    out = []
    for a in re.split("\x0c", new.replace("\x05", "")):
        if a not in old.replace("\x05", "") and "\x05\r\n" not in new and a.count("\r\n") > 2: out.append("lines")
        out += [l for l in a.split("\r\n") if width(l) > 28 and l not in old]
    return out

if __name__ == "__main__":
    import pathlib, sys
    import romance, translate
    R = pathlib.Path(__file__).resolve().parent.parent
    hers = {m for f, m in romance.M["overlay"] + romance.EXITS} | set(romance.NEW); total = 0
    for game, table, ids in (("fomt", 0xF89D4, range(1, 1328)), ("mfomt", translate.MF_TABLE, sorted(hers))):
        d = (R / f"roms/{game}.gba").read_bytes()
        for sid in ids:
            at = struct.unpack_from("<I", d, table + 4 * sid)[0] - 0x08000000
            if not 0 < at < len(d) or d[at:at + 4] != b"RIFF": continue
            for k, t in enumerate(girl_text.strings(dict(girl_text.chunks(d, at)).get(b"STR ", b"\0\0\0\0"))):
                t = t.decode("latin1"); new = text(game, sid, k, t)
                if new != t:
                    total += 1; show = lambda x: x.replace("\x05\x0c", "|").replace("\r\n", "/").replace("\x05", "~").encode("latin1").decode("cp932", "replace")
                    print(f"{game[0]}{sid}.{k}", show(t)[:230], "\n     ->", show(new)[:230], "   <<< MISFIT" + str(misfits(t, new)) if misfits(t, new) else "")
    print(total, "lines"); print("UNUSED", [f for n, f in enumerate(FIXES) if n not in USED])
