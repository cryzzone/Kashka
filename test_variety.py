import unittest
from unittest.mock import patch
from variety import retired, frequent
from language import readable
from gpt_dialog import answer

class Variety(unittest.TestCase):
    def test_short_loops(self):
        for line in ("теперь у меня их две","а я съела две","это ты ещё вторую не видел",
                     "запишу","я запишу!","тогда запишу","у меня их на два ядра всего две",
                     "Бля, теперь у тебя их на 2 ядра всего две","запишу. первая шутка которая зашла"):
            self.assertTrue(retired(line),line)
        for line in ("съела две груши","запишу на видео","я на двух ядрах живу","две"):
            self.assertFalse(retired(line),line)
        self.assertEqual(frequent(["повтор"]*5+["привет"]*8),["повтор"])

    def test_readability(self):
        for line in ("ɛɚ ɯɚɤɚ ɨəɚ","ދެުލްɟ ɸɢɮɚ","hey ɛɚ","мяу ދެުލް","�","???"):
            for lang in ("ru","en"):
                self.assertFalse(readable(line,lang),line)
        for line,lang in [("ну і што?","ru"),("привет 😺","ru"),("42","ru"),("coffee at the café","en")]:
            self.assertTrue(readable(line,lang),line)

    @patch("gpt_dialog.reply",side_effect=["ɛɚ ɯɚɤɚ ɨəɚ","ދެުލްɟ ɸɢɮɚ","hello there"])
    def test_garbage_retry(self,gen):
        self.assertEqual(answer(None,None,[],"how are you?"),"hello there")
        self.assertEqual(gen.call_count,3)

    def test_patterns(self):
        for line in ("бля ну тогда заходи в игру я за гнома", "у тебя шнурки из-под стола торчат",
                     "у тебя шнурки очень смело из под стола торчат", "я тебе блять в биос нассу",
                     "нассу тебе в BIOS", "тогда забирай", "ну теперь уже не смешно!"):
            self.assertTrue(retired(line),line)
        for line in ("у меня шнурки развязались","я за гнома играла вчера","зайди в биос",
                     "тогда забирай меня с работы","мне смешно"):
            self.assertFalse(retired(line),line)

    @patch("gpt_dialog.reply",side_effect=["тогда забирай","ну я запишу","в миске"])
    def test_retry(self,gen):
        history=[("где суп","на кухне")]
        self.assertEqual(answer(None,None,history,"а точнее?",avoid=["я запишу"]),"в миске")
        self.assertEqual(gen.call_args_list[1].args[2],history)

    @patch("gpt_dialog.reply",return_value="теперь не смешно")
    def test_stuck(self,gen):
        a=answer(None,None,[],"а дальше?")
        self.assertFalse(retired(a))
        self.assertNotEqual(answer(None,None,[],"а дальше?",avoid=[a]),a)
        self.assertEqual(gen.call_count,8)
