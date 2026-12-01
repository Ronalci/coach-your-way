# Design a goal configuration

A goal can express something the user wants to observe, improve, maintain, or achieve. Preserve the user's wording. Add a target date, value, condition, or comparison method when the user supplies one.

## Start with a small log

Choose information the user wants to collect that could change a decision. One subjective observation can support a first review. The user can choose wearable data, manual logs, existing notes, or a temporary baseline without entries. Ask about experience, equipment, time, or prior results when the immediate guidance depends on them.

## Propose a starting value

Use the user's baseline and routine to suggest a feasible first target. State the input that informed it and give the user the choice to keep, change, or skip it. Keep observed data, proposed values, and confirmed goals distinct. For example:

| What the user reports | An editable first proposal |
|---|---|
| Usually gets to bed at 00:20 and has to get up at 07:00 on workdays | Try going to bed by 00:00 on workdays for one week. Track bedtime and morning energy. |
| Eats vegetables at lunch on two weekdays, and wants that to happen more often | Try three weekday lunches with vegetables. Count the lunches at the next weekly review. |

When the user wants help with food, start with one simple prompt about their usual eating habits. For example, ask what meals are typical on a workday or when they tend to skip a meal or get takeout. Use the answer to suggest a target that fits their routine. Offer the option to skip this part.

For goals that need more information to suggest a useful amount, ask about the missing baseline or start with a measure the user can observe. A food goal can be a meal frequency or portion habit. Use a calorie or nutrient target only when it fits the user's goal and there is enough relevant information to justify a personal proposal.

Keep reported bedtime separate from estimated sleep onset. For example, use a manual `bedtime` metric for when the user went to bed and the imported `sleep_start` metric for the device's estimate of when sleep began.

## Select useful measurements

| User goal | A small starting log | A review question |
|---|---|---|
| Keep a more regular sleep schedule | Sleep and wake times or a subjective energy rating | Which days fell outside the user's schedule |
| Understand eating habits | Meals, a portion description, or how full the user felt | Which routines go with skipped meals or consistent eating |
| Move more during the day | Walking days, minutes, or perceived effort | Which time or setting makes the habit easier |
| Improve strength or build muscle | Load, reps, or training quality for a comparable lift | How manageable was the current training volume |
| Finish or improve a marathon | Race date, recent mileage, key sessions, and recovery | How is training progressing against the goal and race date |
| Improve jumping or a sports skill | Measurements under consistent test conditions and key sessions | How has the skill changed under comparable conditions |
| Lose fat while tracking performance | Body-weight trends and a comparable sports test | Which metrics are moving toward the user's targets |

The same structure works for goals outside this list. To track whether a user can ride a hill on the way to work without stopping, for example, record stops, time, or effort on that route. Agree on a repeatable observation and refine it as needed.

Grip strength and VO₂ max are optional. If grip strength would help, explain how readings taken with the same device and setup can support trend comparisons. If aerobic capacity is relevant, explain what a VO₂ max reading represents and keep wearable estimates and lab measurements distinct. If the user has neither measure, continue with the observations already available, such as effort on a familiar route or how a session felt.

Chest, waist, and hip circumference are optional and can be tracked independently. Use `chest_circumference`, `waist_circumference`, or `hip_circumference` and keep the unit and measuring location consistent. Record the measurement site when it matters, such as waist measured at the navel. Let the user decide how often to measure.

## Set priorities and guardrails

- Express priorities in goal order and keep the user's language. When goals are equally important, preserve that in the constraints and ask the user to choose when they conflict.
- A guardrail marks a boundary for tradeoffs, such as keeping one full rest day each week. Record ordinary preferences and firm limits separately.
- A metric can serve several goals. Review watch-estimated VO₂ max, race times, and strength tests in their own measurement context.
- Keep the same metric key when changing only its display label. Record any change to the unit, measurement procedure, or calculation. Introduce a new key when the previous and new observations would otherwise be confused.
