# Copyright (c) 2025, NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# Copyright (c) 2026 Zhendong Peng (pzd17@tsinghua.org.cn)
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import pynini
from pynini.lib.pynutil import delete

from tn.processor import Processor
from tn.utils import get_abs_path


class Range(Processor):
    """``10:00-11:00`` reads "mười giờ đến mười một giờ".

    The range is classified as a whole, but each endpoint stays an ordinary raw
    token of its own rule (time, date, decimal, money or measure); only the
    dash becomes a ``range { value: "-" }`` token that is spoken as "đến".
    """

    def __init__(self, rules, cardinal=None, word=None):
        super().__init__("range", token_orders={})
        dash = pynini.cross("-", "đến")
        endpoint = pynini.union(*[rule.tagger for rule in rules]).optimize()
        space = delete(" ").ques
        dash_t = space + self.add_tokens(self.tag_field("value", dash)) + space
        tagger = endpoint + dash_t + endpoint
        if cardinal is not None:
            # 10-20km, 5-10 phút: a bare number before a unit or a counter word is
            # the start of a range, not a number followed by a negative one.
            number = cardinal.add_tokens(cardinal.tag_field("integer", cardinal.raw))
            tagger |= number + dash_t + endpoint
            if word is not None:
                counters = pynini.string_file(get_abs_path("vietnamese/data/range/counters.tsv"))
                counter = word.add_tokens(word.tag_field("value", counters))
                tagger |= number + dash_t + number + delete(" ") + counter
        self.tagger = tagger.optimize()
        self.verbalizer = self.delete_tokens(self.verbalize_field("value", dash))
