# Assembly

Allow a relaxed weekend, not counting printing.

> **Status:** nobody has built one yet. These steps come from the 3D model. If something doesn't fit, please open an issue.
>
> **Read the [safety notes](../README.md#safety) before you start.** Two parts have known weak points: the slack bar (step 30) and the open slot at the winch.

**Tools:** 3D printer, Hacksaw and file, Drill, with 2.4, 3, 3.4, 4.5 and 8.5 mm bits, 16 mm step drill or hole saw, Center punch and hammer, Countersink bit, Vise or clamps, 1.5, 2, 2.5, 3 and 4 mm L-shaped hex keys, Two 13 mm wrenches, and 8 and 10 mm wrenches, Small screwdriver, Soldering iron, Multimeter, Wire strippers and cutters, Utility knife, Calipers and tape measure, Safety glasses.

## Before you start

1. **Measure the parts you bought**
   - Do this before you print or drill.
   - Power bank: no bigger than the shopping list says, with 9 V at 20 W.
   - Winch motor: listings say 65 to 80 rpm at 12 V, and either should do. Measure its shaft, and where its four screw holes are.
   - Coupling: its screw holes must sit on a 24 mm circle.

2. **Load the software**
   - Follow the setup guide to put the program on the Pico.
   - It's easier now than when it's in the robot.

## Put it together

3. **Saw the two rails and two spacers**
   - Rails: 319 mm each, from 1 × 1/8 in 6061-T6 aluminum bar. Spacers: 16 mm each, from 12 mm tube with an 8.4 mm bore.
   - File the ends square and smooth.

   ![Rail holes](images/rails.png)

4. **Mark the holes in both rails**
   - Mark the winch motor's holes in the right rail from the motor itself, not from the drawing.
   - Punch a dent at each center.

5. **Drill the holes**
   - Clamp the bar on scrap wood, and wear safety glasses.
   - Drill 3 mm first, then to size.
   - Use a step drill for the big motor hole.
   - Countersink the slack bar's hole on the outside of each rail.
   - File off every sharp edge, above all where rope can touch.

6. **Melt six inserts into the tub**
   - Set the iron to about 240 °C and let each insert sink in level under its own weight.
   - Work somewhere airy.
   - M4: four in the sides of the rail blocks.
   - M3: two in the tops of the front blocks, for the battery cradle.

7. **Melt eight inserts into the front deck**
   - Set the iron to about 240 °C and let each insert sink in level under its own weight.
   - Work somewhere airy.
   - M4: four in the sides of the rail blocks.
   - M3: two in the tops of the blocks, and one in each side for the cream strap.

8. **Melt two inserts into the front shell**
   - Set the iron to about 240 °C and let each insert sink in level under its own weight.
   - Work somewhere airy.
   - Both M3, in the side tabs.

9. **Melt four inserts into the rear shell**
   - Set the iron to about 240 °C and let each insert sink in level under its own weight.
   - Work somewhere airy.
   - All M3, in the tabs.

10. **Melt four inserts into the brush hood**
   - Set the iron to about 240 °C and let each insert sink in level under its own weight.
   - Work somewhere airy.
   - All M3: two in the rib ends, two in the arm for a sensor pod.

11. **Melt two inserts into the right arm**
   - Set the iron to about 240 °C and let each insert sink in level under its own weight.
   - Work somewhere airy.
   - Both M3, from the outside.

12. **Melt an insert into each flap end**
   - Set the iron to about 240 °C and let each insert sink in level under its own weight.
   - Work somewhere airy.
   - Both M3.

13. **Melt three inserts into the motor sleeve**
   - Set the iron to about 240 °C and let each insert sink in level under its own weight.
   - Work somewhere airy.
   - All M3, in the wide end.

14. **Melt four inserts into the spool**
   - Set the iron to about 240 °C and let each insert sink in level under its own weight.
   - Work somewhere airy.
   - All M3. Keep them level, or the coupling will sit crooked.

15. **Set the converter to 5.0 V**
   - Set the 9 V board to 9 V, as its maker's guide shows. It can give up to 20 V.
   - Plug in the power bank and check for 9 V with a meter. Don't go on with any other reading.
   - Join the converter's input, and turn its small screw until the output reads 5.0 V.
   - Then unplug it.

16. **Stick the boards in the tub**
   - Solder 250 mm wires onto the Pico, wheel driver, motion sensor and current sensor first. The pins are in the wiring steps below.
   - Press each board onto foam tape inside its fence.
   - Screw the motion sensor to its posts with four M2 × 6 screws, chip up.

17. **Screw in the drive motors**
   - Lower each motor in, then slide its shaft out through the side wall.
   - Turn it so that the two screw holes line up, with its wires on top.
   - Use two M3 × 6 flat screws each.

18. **Fit the steel cord roller**
   - Use an M6 × 90 bolt that is smooth in the middle, not threaded all the way. Threads would saw at the cord.
   - Push it right through both rear blocks.
   - Tighten the nut until snug. The cord runs over this bolt.

19. **Bolt the casters to the deck**
   - Use four M5 × 16 screws from below and four nuts inside for each.
   - Swivel each wheel aside to reach its screws.
   - Both must turn freely.

20. **Join the deck to the tub**
   - Push the two parts together.
   - Reach into the deck to put in four M4 × 20 screws, with a nut on each inside the tub.

21. **Wire the 9 V power**
   - Use 20 AWG wire. Cut the red wire from the 9 V board's + and fit half the 2-pin plug to its two ends. The stop button goes there.
   - The button's output goes to POWER + on the winch driver, VM on the wheel driver, and VIN + on the current sensor.
   - VIN − goes to POWER + on the brush driver only, so that it measures just the brush.
   - 9 V board + also goes straight to the converter's IN +.
   - 9 V board − goes to every GND.
   - Put a capacitor across each DRV8871's power terminals, stripe to −.
   - The button is meant to cut power to all four motors.

22. **Wire the 5 V and 3.3 V power**
   - Converter OUT + goes to VSYS on the Pico, and OUT − to GND.
   - Pico 3V3 goes to VCC on the wheel driver, VIN on the current and motion sensors, and both wheel encoders.
   - Leave 3V3, GND, SDA and SCL wires long enough for the edge sensors.

23. **Wire the motor drivers**
   - Right motor to AO1 and AO2, left motor to BO1 and BO2.
   - PWMA GP2, AIN1 GP3, AIN2 GP4.
   - PWMB GP5, BIN1 GP6, BIN2 GP7. STBY GP8.
   - Brush driver: IN1 GP10, IN2 GP11.
   - Winch driver: IN1 GP12, IN2 GP13.
   - Right encoder A and B: GP16 and GP17. Left: GP18 and GP19.

24. **Wire the sensors and stop signal**
   - Current and motion sensors: SDA to GP20, SCL to GP21.
   - GP26 to the winch driver's POWER + through the 20 kΩ resistor, and to GND through the 10 kΩ one. That tells the Pico when the button is pressed.

25. **Fit the hubs and wheels**
   - Slide a hex hub onto each motor shaft, 1 to 2 mm off the wall.
   - Tighten its set screw on the shaft's flat side, with threadlocker.
   - Push on the wheel and add its M4 screw.

26. **Tie the cord to the spool**
   - Press a bearing into the spool.
   - Pass the cord out through the small hole in the other end.
   - Tie it around the coupling's neck with a bowline, and pull it hard to test it.
   - Screw the coupling on with four M3 × 8 screws.

27. **Bolt the winch motor to the right rail**
   - First put an M3 × 12 flat screw through the rail's countersunk hole, and lock it with a nut inside. The motor covers it later.
   - The motor goes on the outside.
   - Use four M4 × 10 screws from the inside, with threadlocker.

28. **Slide the spool onto the motor**
   - Leave about 0.5 mm between the coupling and the rail.
   - Turn it until a set screw faces the shaft's flat side.
   - Tighten both set screws hard, with threadlocker.

29. **Hang the safety shackle**
   - Thread the shackle's bow onto the M8 × 75 bolt, with a spacer on each side.
   - Put the bolt through the right rail from outside.

30. **Hang the slack bar**
   - Slip its right side over the end of the small screw. That end is its hinge.
   - It must swing freely.

31. **Get the left rail ready**
   - Solder 250 mm wires to COM and NC on a switch first.
   - Screw the switch inside the rail, lever to the back, with two M2 × 12 screws and nuts.
   - Add the other M3 × 12 flat screw from outside, with its nut inside.
   - Bolt on the M8 × 20 axle bolt, with its nut inside.

32. **Close the winch with the left rail**
   - Guide it onto the bearing, the slack bar and the long bolt together.
   - Tighten the M8 lock nut.
   - Lift the slack bar and let it drop. The switch should click each time.
   - Try the slack bar again with the robot nose-down at your roof's slope. As drawn, the bar may be too light to click the switch there. If it doesn't click every time, don't use the robot on a roof.

33. **Lower the winch into the body**
   - Set both rails in their slots, and feed the cord out through the back, over the roller and under the slack bar.
   - Use eight M4 × 12 screws from between the rails. The short end of an L-shaped key reaches them.

34. **Wire the winch and slack switch**
   - Its two wires go to the winch driver's OUT 1 and OUT 2.
   - Slack switch: COM to GND, NC to GP14. The switches open to signal a stop, so a broken wire is meant to stop the robot too.
   - Keep all wires clear of the spool.

35. **Test on a box, before the brush goes on**
   - With a meter, check that 9 V, 5 V and 3V3 have no short to GND.
   - Rest the body on a box with its wheels in the air. Keep hands and hair off the spool.
   - Run the setup guide's bench test. Both wheels should turn uphill, and the winch should wind in from the underside of the spool.
   - Lift the slack bar, then let it drop: the winch must stop.
   - Press the red button: everything must stop. Don't go on until it does.

36. **Put the brush motor in its sleeve**
   - Solder 300 mm wires, 20 AWG, to its two power pins first. Its encoder isn't used.
   - Slide it in from the wide end until its shaft comes out.
   - Use two M3 × 6 flat screws from the shaft end.

37. **Put the bristles in the core**
   - Press the bearing into its end of the core first.
   - Cut the strips to length if needed, and slide one into each slot.
   - Lock both ends with a drop of epoxy.

38. **Fix the sleeve inside the hood**
   - Feed the wires out through the middle of the arm.
   - Use three M3 × 8 flat screws from outside.

39. **Slide the brush over the motor**
   - Line up the core's flat with the shaft's flat, and push it all the way on.
   - It should turn without rubbing on the sleeve.

40. **Close the head with the right arm**
   - Bolt the M8 × 25 bolt to the arm first, with its nut inside.
   - Slide the bolt into the bearing.
   - Use two M3 × 12 flat screws.

41. **Screw on the two bumper switches**
   - Solder wires to COM and NC on each first, and wire the two in series.
   - Lay them flat on the shelf, levers forward.
   - Use two M2 × 12 screws and nuts for each.

42. **Hang the bumper flap**
   - Use an M3 × 12 screw at each end.
   - Tighten until snug, then back off a quarter turn so that it swings.
   - Push the flap: both switches should click.

43. **Fit the two edge sensors**
   - Solder five wires to each: VIN, GND, SDA, SCL and XSHUT.
   - Stick it in its pod with foam tape, facing down, and seal the solder joints with silicone. Keep it off the lens.
   - Hold each pod to its arm with two M3 × 8 screws, from the outer side.

44. **Hang the brush on the deck**
   - Slide the arms over the front bosses.
   - The two forward M5 × 25 screws are the hinge. The other two run in the slots.
   - Tighten each lock nut, then back off until the brush lifts and drops by its own weight.

45. **Wire the brush head**
   - Put a plug on each bundle, and lead the deck's side out through the hole at its front. Leave a loop so that the brush can lift.
   - Brush motor to OUT 1 and OUT 2 on the brush driver.
   - Bumper pair: one end to GND, the other to GP15.
   - Both edge sensors: VIN to 3V3, SDA to GP20, SCL to GP21.
   - XSHUT: right sensor to GP22, left to GP9.

46. **Fit the stop button to the rear shell**
   - Solder the other half of the 2-pin plug to its normally closed pair, on 250 mm of 20 AWG wire.
   - Tighten its nut inside the shell.

47. **Fit the battery cradle and power bank**
   - Screw the cradle to the four blocks with M3 × 8 flat screws.
   - Pass the hook-and-loop strap down one front slot, under both rails and up the other.
   - Stick a strip of foam tape under the back of the power bank, and close the strap tight over it, with its port at the front.
   - Plug the USB cable into the 9 V board only.

48. **Put on the rear shell**
   - Plug in the stop button first.
   - Check that no wire can reach the spool.
   - Use four M3 × 8 screws.

49. **Fit the cream strap**
   - Spread it a little and lower it over the front edge of the rear shell.
   - Use an M3 × 8 screw on each side.

50. **Hook on the front shell**
   - Tuck its two front tongues into the windows in the deck, then lower the back onto the cream strap.
   - Use an M3 × 8 screw on each side. Thumb screws make it quicker.
   - This is the lid for the power bank: undo these two screws to plug it in or charge it.

51. **Load the cord onto the spool**
   - Run the winch in slowly and keep the cord tight with a gloved hand, well away from the spool.
   - Wind on only your roof slope's length plus 0.5 m, and never more than 6 m, in even layers. A fuller spool can shed cord over its rim.
   - Pull hard on both ropes' knots, bolts and the shackle.
   - Tie the shackle's pin so that it can't unscrew.
   - The slot at the back is open: keep fingers out whenever the battery is in.

52. **Try it low before any roof**
   - Lean a shingled board on the ground at your roof's slope, and use both ropes.
   - Try the stop button, the slack bar, the bumper and both edge sensors.
   - Stop it halfway, unplug the power bank, and see that the winch holds it for 10 minutes.
   - Have the helper let the clamp go while the robot rolls down: it must stop within 300 mm.
   - Then drop it 300 mm onto the safety rope. Look for cracks, slipping or bent metal. A longer fall could break it.
   - Check every inch of the winch cord for wear, now and before each use.
   - Have someone qualified check the design and both anchors before it goes on a roof.

53. **Plan the job from the ground**
   - This job takes two people, and a dry day.
   - The robot doesn't do away with working at height. Someone still has to set it on the roof edge, and take it off again.
   - Do that from a scaffold tower, or a footed ladder with a stand-off that someone holds. Never get on the roof.
   - Keep the ropes, the ladder and yourselves at least 10 ft (3 m) from any power line.
   - If you can't reach the roof edge that way, don't use the robot.

54. **Get both ropes over the ridge**
   - Throw a light line over the ridge from the ground with a throw weight, away from windows and people.
   - Slide pads made of old garden hose onto both ropes, for the ridge and the far eave. Tape them in place.
   - Use the light line to pull both ropes over, pads and all.

55. **Set two separate anchors**
   - Pick two strong, fixed anchors at ground level on the far side, one for each rope, such as two sound trees. Never use a car, a railing, a vent or a gutter.
   - Tie the winch cord to its own anchor.
   - Hang the rope clamp from the other one with a locking carabiner, and thread the safety rope through it so that rope pulls in freely but grips when the robot pulls back.
   - Pull hard on the robot's end of each rope. Neither may move.

56. **Station a helper at the safety rope**
   - The helper stands on the far side, off to one side of the ropes, and never under the roof's edge.
   - They keep the safety rope snug the whole time, with less than 1 ft (300 mm) of slack. More could let the robot fall far enough to break.
   - As the robot climbs they pull rope in. As it comes down they hold the clamp's cam open with one hand, and let rope out with the other.
   - Wear gloves, and never wrap the rope around a hand.
   - If they let go, the clamp's spring is meant to make it grip.

57. **Set it at the roof's edge**
   - Tie the safety rope to a carabiner on the shackle, with a figure eight.
   - With both ropes tight, set the robot just above the gutter, facing down, with its rope end uphill.
   - Climb down, move the ladder away, and get everyone clear before anything moves.

58. **Climb a little, then tie the stopper knot**
   - From the ground, hold Up on the phone page until the brush is at least 3 ft (1 m) above the eave. Then press Stop.
   - The helper ties a figure eight on a bight in the safety rope, just behind the rope clamp, and clips a carabiner into the loop. It's a backup, meant to stop the robot before the eave.
   - Press This is the start.

59. **Brush the first strip**
   - Keep everyone out from below the roof's edge. If it falls it could badly hurt someone.
   - Tell the helper before you press Start.
   - It's meant to wind itself up, then brush on the way down. The brush sweeps downhill the whole time.
   - Watch the first strip with binoculars. If you see a lot of granules in the gutter or bare shingle, stop.
   - Press Stop at once if the safety rope goes slack.

60. **Bring it down, or bring it back dead**
   - To finish, untie the knot, hold Down until it reaches the edge, and lift it off the way you put it on.
   - If it's stuck or its battery is flat, nobody climbs after it. Untie the winch cord, and have the helper haul it back over the ridge with the safety rope, then lower it from the ridge pad to the ground on the far side with nobody below.
   - Unplug the power bank. Stop using one that has been soaked or dropped.
