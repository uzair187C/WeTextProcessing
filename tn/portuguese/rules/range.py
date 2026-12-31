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


class Range(Processor):
    """``3-5 dias`` reads "três a cinco dias" and ``10-20 R$`` "dez a vinte reais".

    Each endpoint stays an ordinary token of its own rule; only the dash becomes
    a ``range { value: "-" }`` token that is spoken as "a". Endpoints have at most
    three digits, so phone numbers such as 9876-5432 keep their reading. Measures
    read their own ranges, so that the numbers agree with the unit (1-2 h).
    """

    def __init__(self, cardinal, rules):
        super().__init__("range", token_orders={})
        dash = pynini.cross("-", "a")
        short = self.DIGIT**(1, 3)
        number = cardinal.add_tokens(cardinal.tag_field("integer", short @ cardinal.graph))
        endpoint = number | pynini.union(*[(short + self.VSIGMA) @ rule.tagger for rule in rules])
        space = delete(" ").ques
        dash_t = space + self.add_tokens(self.tag_field("value", dash)) + space
        self.tagger = (number + dash_t + endpoint).optimize()
        self.verbalizer = self.delete_tokens(self.verbalize_field("value", dash))
