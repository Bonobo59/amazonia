U = {
770:'{} Forest{}',771:' · harvest {} $',772:'Forest Tribe',773:'Welcome to Amazonia',
774:'''
   <p><b>Amazonia</b> is an <b>asymmetric</b> area-control game for 3 or 4 players.</p>
   <p>On one side, <b>the Protector</b> plays the Forest and its peoples. On the other, <b>2 or 3 Exploiters</b> (Orange, Blue, White) want to profit from its resources.</p>
   <p>The Exploiters are <b>rivals</b>: only one can win. But they all have an interest in holding the Forest back.</p>
   <p class="tip">This tutorial sums up the rules in a few pages. You can also learn by playing: the game only lets you click on legal moves.</p>''',
775:'''
   <h4>An Exploiter wins with 4 Prestige points ⭐</h4>
   <ul><li>Buy a <b>Luxury good</b>: 1 ⭐</li><li>Complete 2 <b>Objectives</b>: 1 ⭐</li><li>Fulfill 3 <b>Contracts</b>: 1 ⭐</li><li>Collect 3 <b>Animal</b> cards: 1 ⭐</li><li>Be the <b>top donor</b> of the Amazon Foundation when Awareness goes from 3 to 4, then from 7 to 8</li></ul>
   <p>Victory is checked at the end of the round. In case of a tie, the richest player wins.</p>
   <h4>The Forest wins when Eco-awareness 🌍 reaches the last space</h4>
   <p>It moves up one space at the end of each round, and the Forest can speed it up: complete Objectives, publish 2 Investigations, create 2 Frescoes or trigger an Event with a strength of 3.</p>''',
776:'''
   <ul><li>The board is made of <b>hexagonal zones</b>. A zone with at least 1 Forest token {} is <b>wooded</b>; with 3 tokens, it is <b>dense</b>.</li>
   <li><b>Deposits</b> hide Gold {} and Oil {} under the trees: whoever removes the last Forest token takes them.</li>
   <li>The <b>3 Arenas</b> (political, media, judicial) move 3 <b>Alignments</b> that change the rules: Objective rewards, minimum wooded zones, Assets drawn and the position of the <b>press token</b>. Left favors the Protector; right favors the Exploiters.</li>
   <li>The <b>River</b> (5 cards, cost 1 to 5) offers Forest cards that the Exploiters buy and the Forest activates.</li>
   <li>The <b>press token</b> {} sits on River slot 1, 2 or 3 depending on the Media Alignment (1 fully right, 3 fully left). The Exploiters can only buy the card under the press token and those to its right (they may also take a face-down Investigation there, for the slot’s price); the Protector can only publish an Investigation under the press token or to its left.</li>
   <li><b>Objectives</b> are patterns to form on the map; <b>Events</b> are revealed when the Exploiters spend their Gold and Oil.</li></ul>''',
777:'How a round works',
778:'''
   <ol class="phases"><li><b>Actions</b>: everyone plays in turn, starting with the First player.</li>
   <li><b>Recovery</b>: the Forest regenerates its tokens, the Exploiters take back their action tokens.</li>
   <li><b>Balance of power</b>: in each Arena, the majority side moves the Alignment one step: to the <b>left</b> if it is the Protector, to the <b>right</b> if it is the Exploiters. If it is already at the end of the track, that side receives a <b>bonus</b>:
     <ul><li><b>Political</b>: fully left, +1 Awareness; fully right, each Exploiter with at least 1 meeple in the Arena gains 1 $ per meeple placed.</li>
     <li><b>Judicial</b>: fully left, the Protector regenerates 3 tokens (after the end-of-round regeneration); fully right, each Exploiter with at least 1 meeple in the Arena draws 1 Protector card per meeple placed, keeps 1 and adds it to their board as if they had bought it, and discards the others.</li>
     <li><b>Media</b>: fully left, the Protector may discard the last River card and replace it with one of their Investigations (even if there is already one or more in the River), before the River shifts; fully right, each Exploiter with at least 1 meeple in the Arena moves up 1 space per meeple placed on the Amazon Foundation track.</li></ul></li>
   <li><b>Victory?</b> An Exploiter with 4 ⭐ or more wins.</li>
   <li><b>Awareness</b>: the pawn moves up one space.</li>
   <li><b>Draw</b>: each Exploiter draws 1, 2 or 3 Assets depending on the Media Alignment (no more Contracts).</li>
   <li><b>River</b>: the first card is discarded, the others slide and a new one arrives.</li>
   <li>The <b>First player</b> pawn passes to the left.</li></ol>
   <p class="tip">In the game, all of this is automatic and animated.</p>''',
779:'An Exploiter’s turn',
780:'''
   <p>On their turn, an Exploiter takes <b>2 actions</b> by placing 2 action tokens {}. Front side: 1 option. Back side {}: 2 options (or the same one twice).</p>
   <p>You may repeat an action already taken this round.</p>
   <h4>Gold and Oil</h4>
   <p>Once per turn, they may spend a {} or a {}:</p>
   <ul><li>for a <b>3rd action</b> (Oil gives a front-side token, Gold a back-side token),</li><li>or to <b>sell</b> it (Oil = 3 $, Gold = 5 $).</li></ul>
   <p>But beware: the spent token goes on the <b>Event</b> card. At the 3rd token, the Event is revealed and becomes a new action for the Forest!</p>''',
781:'The Exploiters’ 5 actions',
782:'''
   <div class="tacts">
   <div>{}<p><b>Deforest</b>: remove a Forest token from an adjacent wooded zone (stored to be sold, 2 max), or drive out a Forest Tribe.</p></div>
   <div>{}<p><b>Exploit</b>: place a crop (Soy, Cattle or Coca) on an adjacent empty zone, or weaken an adjacent opposing crop (the same token only once per turn).</p></div>
   <div>{}<p><b>Harvest</b> all tokens of one type: stored wood (1 $ each), Soy (3 $), Cattle (2 $ per <b>linked</b> empty zone: the whole chain of empty zones touching it counts) or Coca (2 $ per adjacent Exploiter token). A weakened crop only earns 1 $ per unit. The value is shown on each token. A harvested crop gets weakened, then disappears.</p></div>
   <div>{}<p><b>Buy</b>: a River card, a Luxury good (15 $ + Awareness)… or make a <b>donation</b> to the Amazon Foundation.</p></div>
   <div>{}<p><b>Influence</b>: place a meeple in an Arena. Assets are drawn at the end of the round (1 to 3 depending on the media alignment), 5 of each type at most in hand.</p></div></div>
   <p class="tip">“Adjacent” = touching a zone where you already have a token (base camp, crop, meeple…).</p>''',
783:'Exploiter cards',
784:'''
   <ul><li><b>Forest cards bought</b>: slid under your board, they give bonuses. 3 Animals give 1 ⭐, 2 People flip an action token to its back side, and each Spirit lowers the cost of your Assets by 1 $.</li>
   <li><b>Assets</b>: special moves you play from your hand <b>at any time during your turn, without an action</b>, by paying their price (5 Assets max).</li>
   <li><b>Contracts</b>: challenges. When you meet the condition, the Contract slides under an action and <b>strengthens it forever</b>. Every 3 Contracts: 1 ⭐. You immediately draw a new one. You may keep 5 Contracts in hand.</li>
   <li><b>Objectives</b>: form a specific pattern on the board, in any direction. A “production” space of the pattern may also be occupied by a <b>base camp</b>. Each participant receives a participation token (2 tokens = 1 ⭐) and 1, 2 or 3 $ depending on the Political Alignment. <b>Only the Exploiter who completes</b> the Project gains the new action, which they slide to the right of their board (action token, Gold or Oil; the Protector triggers it with strength 1, 2 or 3). The new Objective is only revealed at the <b>end of the player’s turn</b>, like the River.</li></ul>''',
785:'The Forest’s turn',
786:'''
   <p>The Forest takes <b>1, 2 or 3 tokens</b> {} from its supply <b>A</b> and places them on an action: this is the action’s <b>strength X</b>.</p>
   <p>In this version, the Forest takes <b>2 actions per turn</b>. It may keep tokens for later.</p>
   <h4>The token cycle</h4>
   <p>Used tokens stay on the actions (<b>B</b>). At the end of the round: <b>C → A</b> and <b>B → C</b>. A spent token therefore takes <b>two rounds</b> to come back!</p>
   <p>Wood sold by the Exploiters also returns to C. Creating a Fresco or donations to the Foundation regenerate tokens directly into A.</p>''',
787:'The Forest’s 5 actions',
788:'''
   <div class="tacts">
   <div>{}<p><b>Reforest</b>: place X Forest tokens on empty or wooded zones (3 max per zone).</p></div>
   <div>{}<p><b>Protect</b>: place Forest Tribes {} on dense zones (they can no longer be deforested), or move them. When all Tribes are placed, you may also move one from a wooded zone to an Arena, or from an Arena to a dense zone (1 action point per move).</p></div>
   <div>{}<p><b>Resist</b>: weaken X crops adjacent to a Tribe.</p></div>
   <div>{}<p><b>Mobilize</b>: activate a River card that costs X. It then joins the Fresco if its symbol fits there.</p></div>
   <div>{}<p><b>Campaign</b>: place X Tribes in the Arenas, or draw X Investigations.</p></div></div>''',
789:'Frescoes, Investigations, Events',
790:'''
   <ul><li><b>Frescoes</b>: each card activated by Mobilize fills a pattern (Animal, Person, Spirit). At the 3rd, the Fresco is created: 3 tokens regenerated, and 2 Frescoes = 1 Awareness.</li>
   <li><b>Investigations</b>: the Forest places them in the River (and immediately draws back up to 3 in hand), then <b>publishes</b> them if what they expose is true on the board (e.g. 2 mining deposits occupied). It applies the consequence. 2 Investigations = 1 Awareness.</li>
   <li><b>Events</b>: revealed by the Exploiters’ Gold and Oil, these are powerful one-shot actions for the Forest (Wildfire, Drought…).</li>
   <li><b>Objectives</b>: the Forest can complete them too (green side). Awareness moves up 1 to 3 spaces depending on the Political Alignment.</li></ul>''',
791:'Playing on this screen',
792:'''
   <ul><li>Choose an action in the <b>bottom bar</b>, then click the <b>zones highlighted in red</b>.</li>
   <li>Hover over a button or a card: a <b>tooltip</b> appears, and cards get bigger.</li>
   <li>The <b>↶</b> button undoes your last action (except after a draw or a reveal).</li>
   <li>The turn passes automatically to the next player once your actions are done.</li>
   <li><b>Against the AI</b>: choose the number of players and your side. If you take an Exploiter, its color is drawn at random. During the AI’s turn, the banner shows the action it chose and the tokens it used.</li>
   <li><b>Play online</b>: create a table, share the code or invite a player from the lobby. Empty seats can be filled by the AI.</li></ul>
   <p class="tip">Ready? Start a 3-player game against the AI to begin!</p>''',
793:lambda k: k.replace('← Menu','← Menu').replace('‹ Précédent','‹ Previous'),
794:'<button class="btn pri" data-mback="play">Play!</button>',795:'Forest cards',796:'Bought by the Exploiters in the River, activated by the Forest (Mobilize).',
797:'Investigations',798:'Published by the Forest when the facts are verified on the board.',799:'Events',
}
