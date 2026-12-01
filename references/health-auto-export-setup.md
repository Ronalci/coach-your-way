# Set up Health Auto Export once

This setup is for the V0.1 Health Auto Export edition. It uses Apple Watch or iPhone records already available in Apple Health.

## On your iPhone

1. Set up Health Auto Export's iCloud Drive automation under Export → Automated. Select Health Metrics, give the automation its own name, and choose the measurements and sources you want. Use JSON and Export Version 2 where offered. If you want workouts, create a second iCloud Drive automation with Workouts as its data type and use Workout Export Version 2.
2. Choose the day range and enable the automation. Use daily sleep summaries and choose one preferred source when devices provide overlapping totals. You can run Manual Upload for a small recent range to verify setup.
3. On the computer running your agent, open the iCloud Drive folder `Auto Export/<automation name>/` and make its files available locally. Use the specific folder for each automation. The Health Auto Export feature called Sync to Mac uses a separate format. [Health Auto Export iCloud Drive setup](https://help.healthyapps.dev/en/health-auto-export/automations/icloud-drive/)

## In the skill

Tell the agent your private coach workspace, the local automation folders, and which metrics to keep. With Python and filesystem access, it can configure the folders once. From the extracted skill directory:

```sh
python3 scripts/sync_hae.py --workspace "/path/to/private-coach-data" configure \
  --folder "/path/to/Auto Export/Coach Metrics" \
  --folder "/path/to/Auto Export/Coach Workouts" \
  --metric sleep_duration --metric resting_heart_rate --metric workout_duration

python3 scripts/sync_hae.py --workspace "/path/to/private-coach-data" sync
```

Use only the folders you set up. Repeat `--folder` if you have more than one. The helper imports selected fields from new or updated JSON files and keeps existing records. Run the same configure command to change the folders or metric selection. Run `disable` in place of `sync` to stop automatic imports and keep the observations already recorded.

When you ask for an update or review, the agent imports the available files before reading the summary. There is no daily step to enter those measurements again. iOS controls background delivery, so the export may arrive late. The review can show the most recent date it has. [Health Auto Export automation timing](https://help.healthyapps.dev/en/health-auto-export/automations/icloud-drive/#sync-frequency-and-save)

## Optional nutrition records

If your food app writes nutrition into Apple Health, select those measurements in the Health Auto Export automation. The skill accepts `nutrition_energy`, `nutrition_protein`, `nutrition_carbs`, and `nutrition_fat`. For daily totals, use daily grouping with your chosen source and keep the grouping consistent across exports. [Supported Health Auto Export metrics](https://help.healthyapps.dev/en/health-auto-export/getting-started/supported-data/)
