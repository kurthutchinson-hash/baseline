"""Offline regression checks for repeated roster appearances and corrected attempts."""
import os, runpy, shutil, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from eff.refresh import validate_scores, verified_zones


class CatchUp(unittest.TestCase):
    def test_new_player_second_game(self):
        root=Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as td:
            data=Path(td)/"engine/data"
            shutil.copytree(root/"engine/data",data)
            schedule=pd.read_csv(data/"schedule.csv")
            days={}
            for i,game in schedule.query("20261217 <= date <= 20261219").iterrows():
                teams={}
                for home,team in enumerate([game.away,game.home]):
                    player=dict(name="Fixture "+team,espn=900000+sum((j+1)*ord(c)*26**j for j,c in enumerate(team)),
                                m=1,a=3,minutes=24,pts=3)
                    teams[team]=dict(home=home,pts=100+home,pace=98,threes=1,att=3,players=[player])
                days.setdefault(game.date,{})[str(900000000+i)]=teams
            previous=Path.cwd()
            try:
                os.chdir(td)
                with patch("db.connect") as connect:
                    connect.return_value.__enter__.return_value.execute.return_value.fetchall.return_value=sorted(days.items())
                    runpy.run_path(str(root/"update.py"))
            finally:
                os.chdir(previous)
            players=pd.read_csv(data/"players.csv.gz")
            player=players.query("cut==20261219 and name=='Fixture POR'").iloc[0]
            self.assertEqual((player.gp,player.last5,player.a),(2,2,6))

    def test_reclassified_miss(self):
        g=pd.DataFrame([dict(pts=107,points=107,m=11,threes=11,att=29,a=28,tm=12,
                             fm=42,made=42,fa=96,n=96,attempts3=28)])
        for attempts in [27,29]:
            revised=g.assign(att=attempts)
            validate_scores(revised)
            self.assertTrue(verified_zones(revised).all())
        for change in [dict(att=30),dict(threes=12),dict(pts=106)]:
            with self.assertRaises(ValueError):
                validate_scores(g.assign(**change))
        for counts in [dict(attempts3=29),dict(n=95),dict(made=41),dict(attempts3=None)]:
            with self.assertRaises(ValueError):
                verified_zones(g.assign(**counts))


if __name__=="__main__":
    unittest.main()
