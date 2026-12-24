import json

articles = []

# ===================== ARTICLE 1: GLOBAL =====================
articles.append({
    "source_name": "SCMP",
    "source_url": "https://www.scmp.com/news/hong-kong/politics/article/3378861/xi-jinping-fully-affirms-hong-kong-leader-john-lees-work-final-duty-visit-term",
    "published_date": "22 December 2026",
    "headline": "Xi Jinping Fully Affirms John Lee's Work in Final Duty Visit of Term",
    "category": "global",
    "summary_html": (
        '<p>Chief Executive John Lee Ka-chiu travelled to Beijing this week for his annual duty visit '
        '&mdash; his fifth and, administration officials confirmed, his last before the 2027 chief '
        'executive election. Meeting President Xi Jinping on Monday, Lee received an unusually warm '
        'endorsement: Xi said the central government <span class="bw">fully affirmed<span class="tip">'
        '<span class="tip-en">officially and strongly approved of something, leaving no doubt of support</span>'
        '<span class="tip-zh">正式而堅定地表示認同及支持，毫不含糊</span></span></span> the work of Lee\'s '
        'administration, praising the SAR government for comprehensively and accurately implementing the '
        '<span class="bw">one country, two systems<span class="tip"><span class="tip-en">the constitutional '
        'principle under which Hong Kong keeps its own legal and economic system while remaining part of '
        'China</span><span class="tip-zh">香港在保持本身法律及經濟制度的同時，仍然是中國一部分的憲制原則</span>'
        '</span></span> principle. Given the timing, so close to a <span class="bw">leadership transition'
        '<span class="tip"><span class="tip-en">the process of one leader\'s term ending and a successor '
        'taking over</span><span class="tip-zh">一位領袖任期結束、由繼任人接手的過程</span></span></span>, the '
        'meeting carried considerable significance for how Beijing wishes Hong Kong\'s governance to be '
        'perceived both at home and abroad.</p>'
        '<p>During the visit, Lee reported on Hong Kong\'s progress in aligning its newly unveiled '
        '<span class="bw">Five-Year Plan<span class="tip"><span class="tip-en">an official document setting '
        'out a government\'s economic and social goals for the next five years</span><span class="tip-zh">'
        '政府制定未來五年經濟及社會發展目標的官方文件</span></span></span> for economic and social development '
        'with the mainland\'s own 15th Five-Year Plan, which spans 2026 to 2030. Xi urged Hong Kong and Macau '
        'to strengthen <span class="bw">cross-border coordination<span class="tip"><span class="tip-en">'
        'working together across the boundary between two places to achieve a shared goal</span>'
        '<span class="tip-zh">跨越兩地邊界，共同合作以達致共同目標</span></span></span> on both development and '
        'security, and to make fresh contributions to <span class="bw">national rejuvenation<span class="tip">'
        '<span class="tip-en">the revival of a nation\'s strength, pride and influence after a period of '
        'difficulty</span><span class="tip-zh">國家在經歷一段艱難時期後，恢復其實力、尊嚴及影響力</span></span></span> '
        'through what he termed Chinese modernisation. Observers noted that this framing situates the city\'s '
        'own priorities squarely within a broader national project, rather than treating Hong Kong\'s '
        'development as a matter decided solely within its own borders.</p>'
        '<p>Lee, for his part, stressed that the economy and people\'s livelihoods remain the SAR '
        'government\'s core priorities, citing initiatives on housing supply, innovation and deeper '
        'integration with the <span class="bw">Greater Bay Area<span class="tip"><span class="tip-en">the '
        'economic region linking Hong Kong, Macau and nine mainland cities in Guangdong province</span>'
        '<span class="tip-zh">連結香港、澳門及廣東九個內地城市的經濟區域</span></span></span>. Some commentators '
        'read the strength of Xi\'s endorsement, arriving after a year marked by a deadly fire and a '
        'contentious national security verdict, as a signal of continuity rather than change. Others caution '
        'that such a clear steer from the central government may narrow the <span class="bw">room for '
        'manoeuvre<span class="tip"><span class="tip-en">the freedom or flexibility to act or make decisions '
        'without being restricted</span><span class="tip-zh">不受限制地行動或作出決定的自由及彈性</span>'
        '</span></span> available to whichever candidate succeeds Lee, raising questions about the balance '
        'between stability and autonomy going forward.</p>'
    ),
    "summary_zh_html": (
        '<p>行政長官李家超本周前往北京，進行其任內第五次、亦是2027年行政長官選舉前最後一次年度述職。'
        '李家超周一與國家主席習近平會面時，獲得罕有熱烈的肯定：習近平表示，中央政府對李家超領導的政府工作'
        '<span class="bwz">充分肯定</span>，讚揚特區政府全面準確落實<span class="bwz">一國兩制</span>原則。'
        '鑑於時機正值<span class="bwz">換屆過渡</span>前夕，今次會面對北京希望香港管治在國內外呈現的形象，'
        '具有重要意義。</p>'
        '<p>訪京期間，李家超匯報香港將新公布的<span class="bwz">五年規劃</span>，與國家2026至2030年的'
        '五年規劃對接的進展。習近平促請香港及澳門加強<span class="bwz">跨境協作</span>，在發展及安全方面'
        '同步推進，並以「中國式現代化」為兩地注入新動力，為<span class="bwz">民族復興</span>作出新貢獻。'
        '有觀察者指出，這種論述把香港自身的發展優次，牢牢置於更宏大的國家工程之中，而非視之為純粹由香港自行'
        '決定的事務。</p>'
        '<p>李家超則強調，經濟及民生仍是特區政府的核心工作重點，並提到房屋供應、創新科技及深化融入'
        '<span class="bwz">大灣區</span>等舉措。部分評論認為，習近平在經歷了一場致命火災及一宗備受關注的'
        '國安案件裁決後，仍給予李家超如此有力的肯定，象徵的是延續而非改變。惟亦有意見提醒，中央如此明確的'
        '取態，或會收窄下任行政長官的<span class="bwz">發展空間</span>，令社會不得不重新思考穩定與自主之間'
        '應如何平衡。</p>'
    ),
    "image_scene": (
        "Two anonymous senior officials in dark formal suits shaking hands inside a grand mainland reception "
        "hall, a red carpet underfoot and tall pillars behind them; Hong Kong and national flags stand side "
        "by side near a long conference table, aides holding folders waiting quietly near the doorway, soft "
        "overhead lighting giving the room a formal, ceremonial atmosphere."
    ),
    "slides": {
        "topic_en": "John Lee's Final Beijing Duty Visit",
        "background_en": "Chief Executive John Lee met President Xi Jinping in Beijing this week on his last annual duty visit before the 2027 election.",
        "background_zh": "行政長官李家超本周在北京與國家主席習近平會面，這是他在2027年換屆前最後一次年度述職。",
        "background_hl": "last annual duty visit",
        "analysis_en": "Xi's full endorsement signals policy continuity in Beijing's relationship with Hong Kong ahead of a leadership change.",
        "analysis_zh": "習近平全面肯定的取態，顯示北京與香港政府的關係在換屆前依然維持政策延續性。",
        "analysis_hl": "policy continuity",
        "support_en": "Supporters say clear central backing gives the next chief executive a stable foundation for continuing existing policies.",
        "support_zh": "支持者認為，中央明確的支持為下任行政長官延續現行政策提供穩定基礎。",
        "support_hl": "a stable foundation",
        "oppose_en": "Critics counter that such strong signals from Beijing could narrow the next leader's room for independent policymaking.",
        "oppose_zh": "批評者則認為，北京如此強烈的取態，或會收窄下任領袖自主施政的空間。",
        "oppose_hl": "room for independent policymaking",
        "vocab5": [
            {"en": "duty visit", "zh": "述職"},
            {"en": "fully affirm", "zh": "充分肯定"},
            {"en": "Five-Year Plan", "zh": "五年規劃"},
            {"en": "national rejuvenation", "zh": "民族復興"},
            {"en": "leadership transition", "zh": "換屆過渡"},
        ],
        "question_en": "Should a departing leader's legacy be judged mainly by the praise of a higher authority?",
        "question_zh": "一位卸任領袖的政績，應否主要由上級的讚賞來評定？",
        "question_hl": "judged mainly by the praise of a higher authority",
    },
    "cover_text": {
        "zh_kicker": "北京述職",
        "zh_title": ["李家超晉京述職", "獲習近平充分肯定"],
        "zh_hl": "充分肯定",
        "zh_sub": "任內最後一次晉京述職",
        "en": "Xi gives John Lee full backing in final Beijing visit",
    },
    "vocab": [
        {"phrase": "annual briefing", "zh": "年度匯報", "sample": "The annual briefing gives Beijing a formal channel to review Hong Kong's governance face to face."},
        {"phrase": "fully affirm", "zh": "充分肯定", "sample": "When Beijing moves to fully affirm a leader's term, it typically signals strong backing for continuing the same policy direction."},
        {"phrase": "one country, two systems", "zh": "一國兩制", "sample": "Hong Kong's distinct legal system survives under one country, two systems, even as political and economic ties with the mainland deepen."},
        {"phrase": "term limit", "zh": "任期屆滿", "sample": "As Lee approaches his term limit, attention is turning to who might succeed him next year."},
        {"phrase": "development blueprint", "zh": "發展藍圖", "sample": "Hong Kong's new development blueprint lays out targets for housing, innovation and social policy through 2030."},
        {"phrase": "national rejuvenation", "zh": "民族復興", "sample": "Officials increasingly frame Hong Kong's local achievements as contributions to national rejuvenation rather than standalone successes."},
        {"phrase": "cross-border coordination", "zh": "跨境協作", "sample": "Cross-border coordination between Hong Kong and Shenzhen has accelerated as the two cities plan joint infrastructure projects."},
        {"phrase": "Greater Bay Area integration", "zh": "大灣區融合", "sample": "Greater Bay Area integration aims to let goods, capital and talent move more freely between Hong Kong and its neighbouring cities."},
        {"phrase": "policy continuity", "zh": "政策延續性", "sample": "Investors often value policy continuity above dramatic reform, since abrupt changes in direction can unsettle markets."},
        {"phrase": "Beijing's endorsement", "zh": "北京的認可", "sample": "Beijing's endorsement of an outgoing leader can still shape how smoothly the handover to a successor proceeds."},
        {"phrase": "autonomy", "zh": "自主權", "sample": "Debate continues over how much autonomy Hong Kong retains in setting its own economic and social priorities."},
        {"phrase": "governance model", "zh": "管治模式", "sample": "Supporters argue that Hong Kong's governance model combines mainland oversight with local administrative flexibility."},
    ],
    "phrases": [
        {"en": "this development carries considerable weight for...", "zh": "這項發展對...具有相當分量", "sample": "This development carries considerable weight for how the next administration will be perceived."},
        {"en": "commentators have been quick to note that...", "zh": "評論員迅速指出...", "sample": "Commentators have been quick to note that the timing of the visit was no coincidence."},
        {"en": "in the run-up to a change of leadership...", "zh": "在換屆之前...", "sample": "In the run-up to a change of leadership, governments often emphasise continuity over reform."},
        {"en": "this sends an unmistakable signal that...", "zh": "這釋出明確信號，顯示...", "sample": "This sends an unmistakable signal that Beijing wants policy direction to remain unchanged."},
        {"en": "from a governance standpoint...", "zh": "從管治角度而言...", "sample": "From a governance standpoint, strong central backing can simplify decision-making for local officials."},
        {"en": "a case in point is...", "zh": "一個例子正是...", "sample": "A case in point is the push to align Hong Kong's Five-Year Plan with national priorities."},
        {"en": "this raises the broader question of whether...", "zh": "這引伸出一個更大的問題，就是...", "sample": "This raises the broader question of whether local autonomy can coexist with closer national integration."},
        {"en": "viewed from another angle...", "zh": "從另一角度看...", "sample": "Viewed from another angle, firm guidance from above may simply reflect practical necessity in a small, trade-dependent economy."},
        {"en": "this is not to understate the risk that...", "zh": "這並非要低估...的風險", "sample": "This is not to understate the risk that heavy-handed endorsement could stifle independent policymaking."},
        {"en": "a more balanced reading would acknowledge that...", "zh": "較持平的看法應承認...", "sample": "A more balanced reading would acknowledge that both stability and flexibility have their place in governance."},
        {"en": "this underscores the extent to which...", "zh": "這凸顯出...的程度", "sample": "This underscores the extent to which Hong Kong's policy agenda is now shaped by national planning cycles."},
        {"en": "one cannot ignore the fact that...", "zh": "不能忽略的事實是...", "sample": "One cannot ignore the fact that economic headwinds make close coordination with the mainland increasingly attractive."},
        {"en": "taken together, these remarks suggest...", "zh": "綜合而言，這些言論顯示...", "sample": "Taken together, these remarks suggest Beijing intends the next leader to follow a similar path."},
        {"en": "it remains an open question whether...", "zh": "這仍是一個未有定論的問題...", "sample": "It remains an open question whether greater integration will ultimately strengthen or erode Hong Kong's distinctiveness."},
    ],
})

# ===================== ARTICLE 2: POP =====================
articles.append({
    "source_name": "HK01",
    "source_url": "https://hk01.com/%E5%8D%B3%E6%99%82%E5%A8%9B%E6%A8%82/60425292/twins%E5%B0%BE%E5%A0%B4%E6%BC%94%E5%94%B1%E6%9C%83%E5%8B%81%E5%AF%B5%E7%B2%89%E4%BA%8C%E5%BA%A6encore-%E5%BE%87%E7%9C%BE%E8%A6%81%E6%B1%82%E5%8D%B3%E6%99%82%E5%8A%A0%E7%A2%BC%E5%94%B1%E5%A4%9A4%E9%A6%96%E9%81%BA%E7%8F%A0",
    "published_date": "23 December 2026",
    "headline": "Twins Wrap Six-Night 'Sidetrack' Run With Surprise Double Encore",
    "category": "pop",
    "summary_html": (
        '<p>Cantopop duo Twins, comprising Charlene Choi and Gillian Chung, brought their six-night '
        '"Sidetrack" concert series at the Hong Kong Convention and Exhibition Centre to a close on Tuesday, '
        'marking 25 years since their debut. Unlike a conventional greatest-hits show, the set list leaned '
        'heavily on <span class="bw">deep cuts<span class="tip"><span class="tip-en">lesser-known songs by '
        'an artist that are not their famous hits</span><span class="tip-zh">歌手較少為人熟悉、並非主打金曲的歌曲'
        '</span></span></span> and album tracks that rarely made it into previous tours, a deliberate attempt '
        'to give long-time fans a <span class="bw">sense of nostalgia<span class="tip"><span class="tip-en">'
        'a wistful, affectionate feeling of looking back on the past</span><span class="tip-zh">對過去懷有眷戀、'
        '感觸的情懷</span></span></span> rarely offered by mainstream pop concerts.</p>'
        '<p>The finale drew an especially enthusiastic crowd, and after the scheduled set ended, repeated '
        'calls from the audience persuaded the pair to return to the stage for a <span class="bw">second '
        'encore<span class="tip"><span class="tip-en">an additional performance given after a show has '
        'already been extended once, usually by popular demand</span><span class="tip-zh">在演出已經加演一次後，'
        '應觀眾要求再度加演</span></span></span>, changing outfits once more to perform four additional '
        'rarities. At one emotional point in the night, the duo dedicated a song to a pair of longtime fans, '
        'one of whom had recently passed away, prompting <span class="bw">visible emotion<span class="tip">'
        '<span class="tip-en">feelings that can clearly be seen on someone\'s face or in their behaviour</span>'
        '<span class="tip-zh">明顯流露於表情或行為上的情感</span></span></span> throughout the venue. Such '
        'spontaneous gestures, entirely <span class="bw">unscripted<span class="tip"><span class="tip-en">'
        'not planned or written in advance; spontaneous</span><span class="tip-zh">事先未經安排或撰寫，即興而為'
        '</span></span></span>, have become something of a signature for the duo\'s live shows over the '
        'years.</p>'
        '<p>The run also highlighted the show\'s considerable <span class="bw">production values<span class="tip">'
        '<span class="tip-en">the quality of the technical and artistic elements of a show, such as lighting, '
        'sound and staging</span><span class="tip-zh">演出在燈光、音響、舞台設計等技術及藝術層面所呈現的質素'
        '</span></span></span>, from an extensive LED backdrop to a wardrobe budget reportedly running into '
        'seven figures across the week. Beyond the spectacle, commentators have pointed to the concert\'s '
        '<span class="bw">multigenerational appeal<span class="tip"><span class="tip-en">the quality of '
        'attracting interest and enjoyment from people of several different age groups at once</span>'
        '<span class="tip-zh">同時吸引不同年齡層興趣及喜愛的特質</span></span></span>: reports described family '
        'members spanning three generations, including elderly relatives, attending various nights together. '
        'For a genre sometimes dismissed as <span class="bw">disposable entertainment<span class="tip">'
        '<span class="tip-en">entertainment regarded as having little lasting value, meant to be enjoyed '
        'briefly and then forgotten</span><span class="tip-zh">被視為缺乏持久價值、只供短暫消遣的娛樂</span>'
        '</span></span>, the sustained demand for extra shows, which grew from an initial three nights to '
        'six, suggests Cantopop nostalgia still commands a loyal following across age groups in Hong Kong, '
        'one that organisers clearly underestimated when the run was first announced.</p>'
    ),
    "summary_zh_html": (
        '<p>組合Twins（蔡卓妍與鍾欣潼）在香港會議展覽中心一連六場的「Sidetrack」演唱會，於周二晚畫上句號，'
        '適逢二人出道二十五周年。有別於一般主打金曲的演唱會，是次曲目大量選用從未在以往巡演中演出過的'
        '<span class="bwz">冷門歌曲</span>，刻意為一眾老歌迷帶來主流流行演唱會甚少提供的<span class="bwz">懷舊'
        '情懷</span>。</p>'
        '<p>尾場氣氛格外熱烈，正場結束後，觀眾一再要求下，二人再度登台上演<span class="bwz">二度加演</span>，'
        '並再次更換服裝演唱四首罕有歌曲。其中一個感觸時刻，二人將一首歌送給一對相識已久的歌迷，其中一人最近'
        '離世，令全場<span class="bwz">流露感觸</span>。這種<span class="bwz">即興而為</span>、事前並無安排的'
        '舉動，多年來已成為二人演唱會的一大特色。</p>'
        '<p>是次演出亦展現出相當高的<span class="bwz">製作水準</span>，由大型LED背景屏幕到整周合共達七位數字'
        '的服裝預算，皆見一斑。除了場面壯觀，評論亦留意到演出具有<span class="bwz">跨代吸引力</span>：報道指'
        '有家庭祖孫三代，包括年長親屬，一同出席不同場次。對於一個有時被視為<span class="bwz">速食娛樂</span>'
        '的流行音樂類型而言，持續加場的需求顯示，廣東歌的懷舊魅力，在香港仍然跨越年齡層，擁有一班忠實擁躉。'
        '</p>'
    ),
    "image_scene": (
        "A large concert hall stage with a dazzling LED backdrop lighting up a dark arena, two anonymous "
        "female singers mid-performance in sparkling stage outfits, spotlights sweeping over a packed crowd "
        "waving glow sticks and phone lights, confetti drifting down from above, no readable text or branding "
        "visible anywhere in the shot."
    ),
    "slides": {
        "topic_en": "Twins' 25th Anniversary Concert Finale",
        "background_en": "Cantopop duo Twins ended their six-night 25th anniversary concert series at HKCEC with a surprise second encore.",
        "background_zh": "廣東歌組合Twins在香港會展中心一連六場的二十五周年演唱會畫上句號，尾場更意外加開二度安歌。",
        "background_hl": "surprise second encore",
        "analysis_en": "The sold-out run shows Cantopop nostalgia still draws multigenerational audiences in Hong Kong today.",
        "analysis_zh": "全場爆滿的演出反映廣東歌懷舊魅力，至今仍能吸引跨代觀眾。",
        "analysis_hl": "multigenerational audiences",
        "support_en": "Fans argue that such heartfelt, unscripted moments are exactly what keeps live Cantopop concerts special.",
        "support_zh": "歌迷認為，正是這些真摯而即興的時刻，令廣東歌演唱會依然獨一無二。",
        "support_hl": "heartfelt, unscripted moments",
        "oppose_en": "Sceptics counter that lavish production budgets reveal how commercialised grassroots nostalgia acts have become.",
        "oppose_zh": "質疑者則認為，奢華的製作預算正好反映懷舊歌手演出已變得如何商業化。",
        "oppose_hl": "commercialised grassroots nostalgia acts",
        "vocab5": [
            {"en": "sold-out run", "zh": "全院滿座"},
            {"en": "second encore", "zh": "二度加演"},
            {"en": "deep cuts", "zh": "冷門歌曲"},
            {"en": "multigenerational appeal", "zh": "跨代吸引力"},
            {"en": "production values", "zh": "製作水準"},
        ],
        "question_en": "Does a concert's emotional sincerity matter more than its production budget?",
        "question_zh": "演唱會的真摯情感，是否比製作預算更重要？",
        "question_hl": "emotional sincerity",
    },
    "cover_text": {
        "zh_kicker": "Twins尾場",
        "zh_title": ["六場尾聲感動收", "二度加演謝粉絲"],
        "zh_hl": "二度加演",
        "zh_sub": "25周年六場完美落幕",
        "en": "Twins close sold-out six-night 25th anniversary concert run",
    },
    "vocab": [
        {"phrase": "sold-out run", "zh": "全院滿座", "sample": "The sold-out run at HKCEC confirmed that demand for the duo's anniversary shows far exceeded the venue's original schedule."},
        {"phrase": "crowd rapport", "zh": "與觀眾互動默契", "sample": "Decades of crowd rapport let the duo keep a packed arena engaged even during slower, more reflective songs."},
        {"phrase": "fan-voted setlist", "zh": "歌迷投票曲目", "sample": "A fan-voted setlist segment let the audience choose which forgotten album track to hear live."},
        {"phrase": "live rendition", "zh": "現場演繹", "sample": "Critics praised the live rendition of several early-career songs as more emotionally resonant than the studio originals."},
        {"phrase": "costume change", "zh": "換裝環節", "sample": "Each costume change signalled a shift in mood, from upbeat opening numbers to quieter ballads later in the night."},
        {"phrase": "wardrobe budget", "zh": "服裝預算", "sample": "Reports suggested the wardrobe budget alone ran into seven figures across the six-night run."},
        {"phrase": "longtime fanbase", "zh": "長期歌迷", "sample": "Their longtime fanbase has followed the duo through highs and lows for a quarter of a century."},
        {"phrase": "spontaneous gesture", "zh": "即興舉動", "sample": "The spontaneous gesture of dedicating a song to a grieving fan moved much of the audience to tears."},
        {"phrase": "arena spectacle", "zh": "場館視聽盛宴", "sample": "An arena spectacle of lights and screens framed what was otherwise an intimate, nostalgic set list."},
        {"phrase": "milestone anniversary", "zh": "里程碑周年", "sample": "Marking a milestone anniversary gave the duo a reason to revisit songs long absent from their live shows."},
        {"phrase": "crowd demanded", "zh": "觀眾要求", "sample": "The crowd demanded more until the duo relented and returned for an unplanned second encore."},
        {"phrase": "silver jubilee", "zh": "銀禧紀念", "sample": "The run doubled as a silver jubilee celebration, marking exactly 25 years since the duo's debut."},
    ],
    "phrases": [
        {"en": "this performance speaks to a wider trend of...", "zh": "這場演出正好反映...的更廣泛趨勢", "sample": "This performance speaks to a wider trend of veteran acts finding new audiences through nostalgia."},
        {"en": "it would be a mistake to dismiss this as merely...", "zh": "若僅將此視為...未免以偏概全", "sample": "It would be a mistake to dismiss this as merely a marketing exercise."},
        {"en": "beneath the surface of the spectacle lies...", "zh": "在華麗場面背後，其實隱藏著...", "sample": "Beneath the surface of the spectacle lies a genuine, long-standing bond between artist and fan."},
        {"en": "this phenomenon invites us to consider...", "zh": "這現象值得我們思考...", "sample": "This phenomenon invites us to consider why certain acts endure while others fade quickly."},
        {"en": "on one level... on another level...", "zh": "從一個層面看...從另一層面看...", "sample": "On one level, the concert is pure entertainment; on another level, it is a study in brand loyalty."},
        {"en": "far from being a mere...", "zh": "絕非僅僅是...", "sample": "Far from being a mere nostalgia trip, the show revealed a genuinely evolving artistic identity."},
        {"en": "what sets this apart from typical...", "zh": "令此有別於一般...的地方在於", "sample": "What sets this apart from typical farewell tours is the deliberate avoidance of obvious hits."},
        {"en": "this raises an interesting tension between...", "zh": "這帶出...之間有趣的張力", "sample": "This raises an interesting tension between commercial pressure and artistic authenticity."},
        {"en": "it is tempting to read this simply as..., yet...", "zh": "容易將此簡單解讀為...，然而...", "sample": "It is tempting to read this simply as fan service, yet the emotional stakes felt genuine."},
        {"en": "this episode illustrates how...", "zh": "這件事說明了...", "sample": "This episode illustrates how a single gesture can define an entire night's atmosphere."},
        {"en": "arguably, the true draw lies not in... but in...", "zh": "可以說，真正吸引力並非在於...而在於...", "sample": "Arguably, the true draw lies not in spectacle but in shared memory."},
        {"en": "such moments rarely translate well outside...", "zh": "這些時刻甚少能在...以外同樣奏效", "sample": "Such moments rarely translate well outside the room where they happened."},
        {"en": "this says as much about the audience as about...", "zh": "這既反映觀眾，也反映...", "sample": "This says as much about the audience as about the performers themselves."},
        {"en": "whatever one's view of the genre, it is hard to deny that...", "zh": "無論對此曲風有何看法，都難以否認...", "sample": "Whatever one's view of the genre, it is hard to deny the emotional pull of a well-timed encore."},
    ],
})

with open("/tmp/claude-0/-home-user/dc3176ed-8e92-5353-92fc-13fb2e61310f/scratchpad/article1.json", "w", encoding="utf-8") as f:
    json.dump(articles[0], f, ensure_ascii=False, indent=2)

# ===================== ARTICLE 3: SOCIAL =====================
articles.append({
    "source_name": "HK01",
    "source_url": "https://www.hk01.com/%E7%AA%81%E7%99%BC/60424443/%E6%9C%89%E7%89%87-%E5%B1%AF%E9%96%80%E5%AF%8C%E6%B3%B0%E5%95%86%E5%A0%B4%E9%85%92%E6%A8%93%E7%88%86%E7%88%AD%E5%9F%B7-%E7%B6%93%E7%90%86%E6%80%92%E8%BF%BD%E5%87%BA%E5%BA%97%E7%88%86%E7%B2%97-%E5%90%8C%E4%BA%8B%E6%8B%89%E4%BD%8F%E5%8B%B8%E9%98%BB",
    "published_date": "22 December 2026",
    "headline": "Restaurant Manager Filmed Cursing at Diners in Tuen Mun Mall Dispute",
    "category": "social",
    "summary_html": (
        '<p>A video circulating widely online this week shows a restaurant manager at a Chinese restaurant '
        'in Tuen Mun\'s Fu Tai Shopping Centre chasing a group of diners through the mall while shouting '
        'profanities, before a colleague <span class="bw">physically restrained<span class="tip">'
        '<span class="tip-en">stopped from moving or acting by someone holding onto you with force</span>'
        '<span class="tip-zh">被人以身體力量按住或拉住，阻止其行動</span></span></span> him. According to '
        'accounts shared alongside the footage, the confrontation began after diners complained about a '
        'cashier\'s attitude while settling their bill, a grievance that <span class="bw">escalated'
        '<span class="tip"><span class="tip-en">became more serious or intense very quickly</span>'
        '<span class="tip-zh">事態迅速變得更嚴重或激烈</span></span></span> far beyond what the original '
        'complaint seemed to warrant.</p>'
        '<p>Police confirmed they were called to the scene after reports from both sides, but found no '
        'injuries and classified the matter as a civil dispute rather than a criminal one. Even so, the '
        'footage spread rapidly once uploaded, drawing a wave of <span class="bw">public scrutiny<span class="tip">'
        '<span class="tip-en">close and critical examination of someone\'s actions by the general public</span>'
        '<span class="tip-zh">公眾對某人行為所作的仔細及批判性審視</span></span></span> and prompting many '
        'commenters to weigh in on who, if anyone, was most at fault. Some viewers criticised the manager\'s '
        '<span class="bw">loss of composure<span class="tip"><span class="tip-en">the act of becoming '
        'visibly upset, angry or flustered after losing one\'s calm</span><span class="tip-zh">失去冷靜，情緒'
        '明顯變得激動或慌亂</span></span></span> as unacceptable for frontline staff, while others argued that '
        'mounting pressure in Hong Kong\'s competitive catering trade makes such outbursts from '
        '<span class="bw">frontline staff<span class="tip"><span class="tip-en">employees who deal directly '
        'with customers, rather than working behind the scenes</span><span class="tip-zh">直接與顧客接觸的員工，'
        '有別於幕後工作人員</span></span></span>, while regrettable, unsurprising.</p>'
        '<p>The episode has reignited a familiar debate about <span class="bw">customer service standards'
        '<span class="tip"><span class="tip-en">the expected level of politeness, helpfulness and '
        'professionalism shown to customers</span><span class="tip-zh">對待顧客時應有的禮貌、樂於助人及專業'
        '程度</span></span></span> in Hong Kong and the toll that confrontational customers can take on '
        '<span class="bw">staff morale<span class="tip"><span class="tip-en">the overall level of confidence, '
        'satisfaction and enthusiasm felt by employees</span><span class="tip-zh">員工整體的士氣、滿足感及工作'
        '熱誠</span></span></span>. Industry figures have long argued that service workers are rarely trained '
        'to <span class="bw">de-escalate<span class="tip"><span class="tip-en">to make a tense or hostile '
        'situation calmer and less likely to turn into conflict</span><span class="tip-zh">使緊張或敵對的局面'
        '緩和，減低演變成衝突的機會</span></span></span> conflict, leaving many to react instinctively rather '
        'than diplomatically when provoked. At the same time, the speed with which ordinary disputes are now '
        'recorded and uploaded raises separate questions about whether the <span class="bw">court of public '
        'opinion<span class="tip"><span class="tip-en">a situation in which the public, rather than a formal '
        'legal process, judges whether someone\'s behaviour was right or wrong</span><span class="tip-zh">'
        '並非透過正式法律程序，而是由公眾輿論來判斷某人行為是非對錯的情況</span></span></span>, rather than any '
        'formal process, has effectively become the first place such incidents are judged.</p>'
    ),
    "summary_zh_html": (
        '<p>一段在網上廣泛流傳的片段顯示，屯門富泰商場一間中式酒樓的經理，怒追一班顧客穿過商場，並高聲爆粗，'
        '其後被同事<span class="bwz">強行按住</span>。根據片段流出後的相關說法，事件源於顧客結賬時投訴收銀員'
        '態度欠佳，其後事態<span class="bwz">急速升級</span>，遠超最初投訴本身的嚴重程度。</p>'
        '<p>警方確認接獲雙方報案到場，惟未發現有人受傷，並將事件列為民事糾紛而非刑事案件處理。儘管如此，'
        '片段上載後迅速傳開，引來大量<span class="bwz">公眾審視</span>，不少網民紛紛評論誰人才是過錯一方。'
        '部分網民批評該名經理<span class="bwz">情緒失控</span>，對一線員工而言並不恰當；亦有人認為，香港飲食'
        '業競爭激烈、壓力沉重，令<span class="bwz">前線員工</span>偶爾情緒失控雖然遺憾，卻不足為奇。</p>'
        '<p>事件再度引發本港對<span class="bwz">顧客服務水平</span>的常見爭論，以及顧客衝突對<span class="bwz">'
        '員工士氣</span>所造成的打擊。業界人士一直指出，前線員工甚少接受<span class="bwz">化解衝突</span>的'
        '訓練，令許多人在受到挑釁時，往往只能憑本能反應，而非理性應對。與此同時，日常糾紛如今被迅速拍下並'
        '上載的速度，亦帶出另一問題：究竟是正式程序，抑或是<span class="bwz">公眾輿論審判</span>，已事實上'
        '成為此類事件最先被評斷的場所。</p>'
    ),
    "image_scene": (
        "A brightly lit shopping mall corridor outside a Chinese restaurant, anonymous diners glancing back "
        "as a uniformed restaurant staff member is held back by a colleague near the entrance, onlookers with "
        "shopping bags pausing to watch, a phone visibly raised nearby recording the scene, no readable "
        "signage in view."
    ),
    "slides": {
        "topic_en": "Tuen Mun Restaurant Manager Dispute",
        "background_en": "A video shows a Tuen Mun restaurant manager chasing diners through a mall while swearing, after a billing complaint escalated.",
        "background_zh": "一段片段顯示，屯門一名酒樓經理因結賬投訴事件升溫，怒追顧客穿過商場並爆粗。",
        "background_hl": "escalated",
        "analysis_en": "The viral clip has reopened debate about customer service pressure and public shaming through social media.",
        "analysis_zh": "這段瘋傳片段再度引發有關顧客服務壓力，以及社交媒體公審的討論。",
        "analysis_hl": "public shaming",
        "support_en": "Some argue the video rightly exposes unacceptable behaviour that customers should never have to tolerate.",
        "support_zh": "有人認為，片段正好揭露顧客不應容忍的不當行為，值得公開曝光。",
        "support_hl": "unacceptable behaviour",
        "oppose_en": "Others warn that filming and posting disputes online can unfairly ruin a worker's reputation before any formal investigation.",
        "oppose_zh": "亦有人警告，將糾紛拍下並上載網絡，或會在正式調查前，不公平地毀掉一名員工的聲譽。",
        "oppose_hl": "unfairly ruin a worker's reputation",
        "vocab5": [
            {"en": "viral clip", "zh": "瘋傳片段"},
            {"en": "loss of composure", "zh": "情緒失控"},
            {"en": "civil dispute", "zh": "民事糾紛"},
            {"en": "public shaming", "zh": "網絡公審"},
            {"en": "de-escalate", "zh": "化解衝突"},
        ],
        "question_en": "Should people think twice before filming and posting a stranger's angry outburst online?",
        "question_zh": "在網上拍攝並上載陌生人發怒的片段前，大家是否應該三思？",
        "question_hl": "think twice before filming",
    },
    "cover_text": {
        "zh_kicker": "屯門酒樓",
        "zh_title": ["經理怒追爆粗", "同事死命拉住"],
        "zh_hl": "怒追爆粗",
        "zh_sub": "警方列作民事糾紛",
        "en": "Tuen Mun restaurant manager filmed swearing at diners",
    },
    "vocab": [
        {"phrase": "civil dispute", "zh": "民事糾紛", "sample": "Police classified the confrontation as a civil dispute rather than pursuing criminal charges."},
        {"phrase": "footage firestorm", "zh": "片段引發的輿論風暴", "sample": "The footage firestorm forced the restaurant to issue a statement within a day of the clip surfacing."},
        {"phrase": "service employee", "zh": "服務業員工", "sample": "Service employees in Hong Kong rarely receive formal guidance on handling an irate customer."},
        {"phrase": "verbal confrontation", "zh": "口角衝突", "sample": "The verbal confrontation drew a small crowd of onlookers before mall security intervened."},
        {"phrase": "online pile-on", "zh": "網民圍攻", "sample": "An online pile-on can spiral within hours, long before any official account of events emerges."},
        {"phrase": "service-sector pressure", "zh": "服務業壓力", "sample": "Long hours and low pay contribute to service-sector pressure that occasionally boils over into public outbursts."},
        {"phrase": "mall security", "zh": "商場保安", "sample": "Mall security was reportedly called in to calm the situation before police arrived."},
        {"phrase": "workplace stress", "zh": "工作壓力", "sample": "Unchecked workplace stress can erode an employee's ability to stay calm under pressure."},
        {"phrase": "onlooker's recording", "zh": "途人錄影", "sample": "The onlooker's recording became the only evidence either side could point to once police got involved."},
        {"phrase": "lasting stigma", "zh": "揮之不去的污名", "sample": "A single lapse in temper, once filmed, can leave a lasting stigma that outweighs years of otherwise ordinary service."},
        {"phrase": "conflict resolution training", "zh": "衝突化解訓練", "sample": "Few retail or catering staff receive proper conflict resolution training before facing the public."},
        {"phrase": "disproportionate reaction", "zh": "反應過激", "sample": "Many viewers felt the manager's disproportionate reaction far outweighed the original complaint."},
    ],
    "phrases": [
        {"en": "incidents like this lay bare...", "zh": "類似事件正好揭示...", "sample": "Incidents like this lay bare the pressures facing frontline service workers."},
        {"en": "it is easy to rush to judgement when...", "zh": "當...時，人們容易妄下判斷", "sample": "It is easy to rush to judgement when only a few seconds of footage are available."},
        {"en": "context is too often missing from...", "zh": "...往往缺乏來龍去脈", "sample": "Context is too often missing from clips that circulate without the full story."},
        {"en": "this is symptomatic of a broader problem with...", "zh": "這正反映...更廣泛的問題", "sample": "This is symptomatic of a broader problem with how service industries manage conflict."},
        {"en": "however justified the initial complaint, it does not follow that...", "zh": "無論最初的投訴有多合理，也不代表...", "sample": "However justified the initial complaint, it does not follow that any response is acceptable."},
        {"en": "what often goes unexamined is...", "zh": "往往被忽略的是...", "sample": "What often goes unexamined is the chronic understaffing behind many customer-facing roles."},
        {"en": "there is a fine line between... and...", "zh": "...與...之間其實只有一線之差", "sample": "There is a fine line between holding someone accountable and subjecting them to mob justice."},
        {"en": "the rush to share such footage overlooks...", "zh": "急於分享此類片段，卻忽略了...", "sample": "The rush to share such footage overlooks the harm it can do before any facts are verified."},
        {"en": "this incident did not occur in isolation...", "zh": "這宗事件並非個別事件...", "sample": "This incident did not occur in isolation; similar flashpoints recur across the catering trade."},
        {"en": "however understandable the frustration, one must ask whether...", "zh": "無論這份不滿有多可以理解，也必須問...", "sample": "However understandable the frustration, one must ask whether cursing at customers was ever justifiable."},
        {"en": "the online response says less about the individual than about...", "zh": "網上反應與其說是針對該人，不如說反映...", "sample": "The online response says less about the individual than about wider anxieties over service standards."},
        {"en": "proportionality matters when...", "zh": "當...時，相稱性十分重要", "sample": "Proportionality matters when the public decides how harshly to judge a single lapse in temper."},
        {"en": "left unaddressed, such pressures tend to...", "zh": "若不正視，這些壓力往往會...", "sample": "Left unaddressed, such pressures tend to resurface in other, similarly public ways."},
    ],
})

# ===================== ARTICLE 4: CAREER =====================
articles.append({
    "source_name": "The Standard",
    "source_url": "https://www.thestandard.com.hk/news/article/352031/HK-hiring-outlook-positive-for-Q1-2027",
    "published_date": "23 December 2026",
    "headline": "Hong Kong's Hiring Outlook Stays Positive but Cools for Q1 2027",
    "category": "career",
    "summary_html": (
        '<p>Hong Kong employers remain cautiously willing to hire heading into the new year, according to '
        'ManpowerGroup\'s latest quarterly survey of 501 local firms, even as sentiment has softened from the '
        'previous quarter. The seasonally adjusted <span class="bw">net employment outlook<span class="tip">'
        '<span class="tip-en">a survey measure showing the balance between employers planning to hire and '
        'those planning to cut jobs</span><span class="tip-zh">調查指標，反映計劃增聘與計劃裁員的僱主比例之間'
        '的差額</span></span></span> for the first quarter of 2027 came in at 5 percent, down nine percentage '
        'points from the fourth quarter, and well below the wider Asia-Pacific average of 38 percent, '
        'underscoring just how far Hong Kong\'s recovery still <span class="bw">lags behind<span class="tip">'
        '<span class="tip-en">develops or progresses more slowly than something else being compared to it</span>'
        '<span class="tip-zh">發展或進度比用作比較的對象緩慢</span></span></span> many of its regional peers.</p>'
        '<p>Roughly 23 percent of employers surveyed plan to add staff over the next three months, while 18 '
        'percent expect to cut <span class="bw">headcount<span class="tip"><span class="tip-en">the total '
        'number of people employed by a company or organisation</span><span class="tip-zh">機構或公司僱用的'
        '總人數</span></span></span>, leaving a modest net gain once the two figures are weighed against each '
        'other. The outlook varies sharply by sector: services firms reported the strongest intentions to '
        'hire, at plus 25 percent, followed by finance and insurance at plus 17 percent and manufacturing at '
        'plus 16 percent. Healthcare and social services, by contrast, posted a <span class="bw">deeply '
        'negative reading<span class="tip"><span class="tip-en">a survey result showing a strongly '
        'unfavourable or pessimistic outcome</span><span class="tip-zh">調查結果顯示出強烈負面或悲觀的情況'
        '</span></span></span> of minus 18 percent, with construction and real estate not far behind at minus '
        '9 percent, reflecting how unevenly the slowdown has spread across industries.</p>'
        '<p>Separately, government projections suggest vacancies suitable for university graduates have '
        'fallen by roughly 60 percent since 2022, a decline analysts attribute partly to rising '
        '<span class="bw">automation<span class="tip"><span class="tip-en">the use of machines or technology '
        'to perform tasks that were previously done by people</span><span class="tip-zh">利用機器或科技執行'
        '以往由人手處理的工作</span></span></span> and the growing adoption of artificial intelligence in '
        '<span class="bw">entry-level roles<span class="tip"><span class="tip-en">jobs suitable for people '
        'with little or no previous work experience, often the first step in a career</span><span class="tip-zh">'
        '適合缺乏或只有少量工作經驗人士擔任的職位，通常是事業的第一步</span></span></span>. Even so, officials '
        'still expect an overall <span class="bw">manpower shortfall<span class="tip"><span class="tip-en">'
        'a situation in which there are not enough workers available to meet demand</span><span class="tip-zh">'
        '可用勞動力不足以應付需求的情況</span></span></span> of about 130,000 workers by 2028, down from an '
        'earlier estimate of 180,000, as an ageing workforce continues to retire faster than younger workers '
        'can replace it. ManpowerGroup\'s own researchers point to persistent <span class="bw">skills '
        'mismatches<span class="tip"><span class="tip-en">a situation where the abilities workers have do not '
        'match the abilities employers actually need</span><span class="tip-zh">勞工所具備的技能，與僱主實際'
        '所需技能不相符的情況</span></span></span> as the underlying reason many vacancies remain unfilled even '
        'as unemployment holds steady, suggesting the city\'s labour market problem is increasingly one of '
        'mismatch rather than simple shortage.</p>'
    ),
    "summary_zh_html": (
        '<p>根據人力資源機構萬寶盛華最新一份訪問五百零一間本地企業的季度調查，香港僱主對新一年的招聘意欲維持'
        '審慎樂觀，惟情緒已較上季轉弱。經季節性調整後，2027年第一季的<span class="bwz">淨就業展望指數</span>'
        '為百分之五，較第四季下跌九個百分點，亦遠低於亞太區整體百分之三十八的平均水平，反映本港的復甦步伐'
        '仍大幅<span class="bwz">落後於</span>區內不少經濟體。</p>'
        '<p>受訪僱主中，約百分之二十三計劃於未來三個月增聘人手，百分之十八則預期會削減<span class="bwz">'
        '僱員人數</span>，兩者相抵後僅錄得輕微淨增長。各行業表現差異顯著：服務業招聘意欲最強，淨值為正百分之'
        '二十五，其次是金融及保險業的正百分之十七，以及製造業的正百分之十六。相反，醫療及社會服務業則錄得'
        '<span class="bwz">嚴重負面數值</span>，低見負百分之十八，建築及地產業亦不遑多讓，為負百分之九，反映'
        '是次放緩對各行業的影響並不平均。</p>'
        '<p>另外，政府推算顯示，適合大學畢業生的職位空缺自2022年以來已大減約六成，分析指部分原因是'
        '<span class="bwz">自動化</span>程度上升，以及人工智能在<span class="bwz">入門職位</span>中日漸普及'
        '所致。即使如此，官方仍預期到2028年，本港整體<span class="bwz">人力短缺</span>約為十三萬人，較早前'
        '十八萬人的估算有所下調，原因是人口老化下，勞動人口退休速度持續快過年輕一代可以填補的速度。萬寶盛華'
        '的研究人員指出，持續存在的<span class="bwz">技能錯配</span>，才是即使失業率維持穩定，許多職位空缺'
        '依然無人填補的根本原因，顯示本港勞工市場的問題，已逐漸由單純的人力短缺，轉為更複雜的錯配問題。</p>'
    ),
    "image_scene": (
        "A modern Hong Kong office floor with rows of empty desks and a few anonymous employees working at "
        "computers, a large window showing the city's skyline of office towers at dusk, a noticeboard with "
        "job vacancy slips pinned up, a calculator and papers scattered on a nearby desk, no readable text "
        "visible."
    ),
    "slides": {
        "topic_en": "Hong Kong's Cooling Q1 2027 Hiring Outlook",
        "background_en": "A ManpowerGroup survey found Hong Kong's net employment outlook for Q1 2027 fell to just 5 percent, far below the regional average.",
        "background_zh": "萬寶盛華調查發現，香港2027年第一季淨就業展望指數跌至僅百分之五，遠低於區內平均水平。",
        "background_hl": "fell to just 5 percent",
        "analysis_en": "The figures reveal sharp differences between booming service-sector hiring and shrinking healthcare and construction jobs.",
        "analysis_zh": "數字顯示，蓬勃的服務業招聘與萎縮的醫療及建造業職位之間存在明顯差距。",
        "analysis_hl": "sharp differences",
        "support_en": "Optimists note the outlook remains positive overall, and most employers still plan no layoffs at all.",
        "support_zh": "樂觀者指出，整體展望仍然維持正數，而且大部分僱主根本無意裁員。",
        "support_hl": "remains positive overall",
        "oppose_en": "Sceptics counter that persistent skills mismatches, not a lack of jobs, are what truly hold graduates back.",
        "oppose_zh": "質疑者則認為，持續存在的技能錯配，而非職位不足，才是真正拖累畢業生的原因。",
        "oppose_hl": "persistent skills mismatches",
        "vocab5": [
            {"en": "net employment outlook", "zh": "淨就業展望指數"},
            {"en": "headcount", "zh": "僱員人數"},
            {"en": "skills mismatch", "zh": "技能錯配"},
            {"en": "manpower shortfall", "zh": "人力短缺"},
            {"en": "entry-level role", "zh": "入門職位"},
        ],
        "question_en": "Is Hong Kong's job market problem really a shortage of workers or a mismatch of skills?",
        "question_zh": "香港就業市場的真正問題，究竟是人手短缺，還是技能錯配？",
        "question_hl": "shortage of workers or a mismatch of skills",
    },
    "cover_text": {
        "zh_kicker": "就業展望",
        "zh_title": ["明年首季指數", "僅得5%遜預期"],
        "zh_hl": "5%",
        "zh_sub": "遠遜亞太區均值38%",
        "en": "Hong Kong Q1 2027 hiring outlook slips to 5 percent",
    },
    "vocab": [
        {"phrase": "net employment outlook", "zh": "淨就業展望指數", "sample": "The net employment outlook fell for the second straight quarter, reflecting growing caution among employers."},
        {"phrase": "quarter-on-quarter change", "zh": "按季變化", "sample": "The quarter-on-quarter change showed sentiment cooling even though the outlook stayed technically positive."},
        {"phrase": "labour market slack", "zh": "勞動市場寬鬆度", "sample": "Rising labour market slack in some sectors coexists uneasily with chronic shortages in others."},
        {"phrase": "recruitment slowdown", "zh": "招聘放緩", "sample": "A recruitment slowdown in healthcare contrasted sharply with continued expansion in financial services."},
        {"phrase": "wage growth forecast", "zh": "工資增長預測", "sample": "Despite the softer outlook, the wage growth forecast for next year remains modestly positive."},
        {"phrase": "fresh-graduate opening", "zh": "新畢業生職位", "sample": "Fresh-graduate openings have become scarcer as firms automate many of the tasks junior staff once handled."},
        {"phrase": "ageing workforce", "zh": "人口老化勞動力", "sample": "An ageing workforce means retirements are outpacing the number of young workers entering the market."},
        {"phrase": "entry-level automation", "zh": "入門職位自動化", "sample": "Entry-level automation has made it harder for fresh graduates to gain a first foothold in some industries."},
        {"phrase": "sector-specific downturn", "zh": "個別行業衰退", "sample": "The sector-specific downturn in construction stands in sharp contrast to resilient demand in financial services."},
        {"phrase": "junior-role scarcity", "zh": "初級職位稀缺", "sample": "Junior-role scarcity is pushing some graduates to accept positions well below their qualifications."},
        {"phrase": "upskilling programme", "zh": "技能提升課程", "sample": "Several firms have launched upskilling programmes to bridge the city's persistent skills mismatch."},
        {"phrase": "layoff risk", "zh": "裁員風險", "sample": "Workers in construction and healthcare now face a noticeably higher layoff risk than those in services."},
    ],
    "phrases": [
        {"en": "the headline figure masks a more complicated picture of...", "zh": "這個整體數字背後，其實隱藏著更複雜的...情況", "sample": "The headline figure masks a more complicated picture of winners and losers across sectors."},
        {"en": "drilling down into the data reveals...", "zh": "深入分析數據可見...", "sample": "Drilling down into the data reveals just how uneven the slowdown has been."},
        {"en": "this divergence between sectors points to...", "zh": "行業之間的這種分歧，正好反映...", "sample": "This divergence between sectors points to deeper structural shifts in the economy."},
        {"en": "the figures should be read with some caution, given that...", "zh": "鑑於...，這些數字應該審慎解讀", "sample": "The figures should be read with some caution, given how quickly sentiment can shift quarter to quarter."},
        {"en": "what the statistics do not capture is...", "zh": "統計數字未能反映的是...", "sample": "What the statistics do not capture is the personal anxiety felt by workers in shrinking industries."},
        {"en": "a shortage in one sector can coexist with a surplus in another when...", "zh": "當...時，某行業的短缺也可與另一行業的過剩並存", "sample": "A shortage in one sector can coexist with a surplus in another when skills do not transfer easily."},
        {"en": "this trend shows no sign of reversing anytime soon...", "zh": "此趨勢短期內未見逆轉跡象", "sample": "This trend shows no sign of reversing anytime soon as automation spreads further."},
        {"en": "the real test will come when...", "zh": "真正的考驗將在...時才會出現", "sample": "The real test will come when the next downturn forces firms to choose between retraining and layoffs."},
        {"en": "structurally speaking, the problem lies less in... and more in...", "zh": "從結構上看，問題與其說在於...不如說在於...", "sample": "Structurally speaking, the problem lies less in overall demand and more in mismatched skills."},
        {"en": "policymakers face a difficult balancing act between...", "zh": "政策制定者面對...之間的艱難平衡", "sample": "Policymakers face a difficult balancing act between protecting jobs and encouraging productivity-boosting automation."},
        {"en": "left unaddressed, this imbalance risks...", "zh": "若不正視，這種失衡恐怕會...", "sample": "Left unaddressed, this imbalance risks leaving an entire generation of graduates underemployed."},
        {"en": "it would be premature to conclude that...", "zh": "現在便斷言...未免言之過早", "sample": "It would be premature to conclude that the labour market has turned a corner."},
        {"en": "the data invites a broader reckoning with...", "zh": "這些數字促使我們更廣泛地正視...", "sample": "The data invites a broader reckoning with how automation is reshaping entry-level work."},
    ],
})

# ===================== TREND =====================
trends = [{
    "platforms": ["threads", "ig"],
    "headline": "👵🎤 Twins Fans Go Viral Over 100-Year-Old Grandma's Six-Night Marathon",
    "summary_html": (
        "<p>Clips from Twins' sold-out \"Sidetrack\" finale have been circulating widely on Threads and "
        "Instagram this week, but the moment drawing the most attention has little to do with the setlist "
        "itself. Several posts highlight a 100-year-old grandmother who reportedly attended all six nights "
        "of the run, seated in the front rows each time with relatives close by, sparking a wave of "
        "affectionate comments about "
        '<span class="bw">intergenerational fandom<span class="tip"><span class="tip-en">devoted enthusiasm '
        'for a celebrity or group that is shared across different age groups within the same family or '
        "community</span><span class=\"tip-zh\">家庭或社群中不同年齡層人士，對同一個藝人或組合所共同抱有的熱烈"
        "支持</span></span></span> rarely seen directed at a Cantopop act.</p>"
        '<p>Alongside the grandmother clips, footage of the night\'s unplanned second encore has '
        '<span class="bw">racked up<span class="tip"><span class="tip-en">accumulated or built up a large '
        'number of something, such as views or likes</span><span class="tip-zh">累積或建立起大量的數量，例如'
        '觀看次數或讚好</span></span></span> hundreds of thousands of views, with commenters praising the '
        "duo's willingness to deviate from a tightly scheduled show. The combination of raw, "
        '<span class="bw">unedited footage<span class="tip"><span class="tip-en">video recordings that have '
        'not been cut, altered or polished before being shared</span><span class="tip-zh">未經剪接、修改或'
        '美化而直接分享的影片片段</span></span></span> and heartfelt captions has turned an already '
        "sentimental concert into a broader online moment about nostalgia, "
        '<span class="bw">family bonding<span class="tip"><span class="tip-en">the process of building '
        'closer emotional ties between family members through shared experiences</span><span class="tip-zh">'
        '透過共同經歷，加深家庭成員之間情感聯繫的過程</span></span></span> and what some users describe as a '
        'rare, unscripted <span class="bw">authenticity<span class="tip"><span class="tip-en">the quality of '
        'being genuine, real and not staged or artificial</span><span class="tip-zh">真實、沒有造作或虛假的'
        '特質</span></span></span> increasingly absent from <span class="bw">manufactured pop moments'
        '<span class="tip"><span class="tip-en">scenes or events in popular entertainment that are '
        'deliberately planned and staged to look spontaneous</span><span class="tip-zh">流行娛樂中刻意安排、'
        "設計成看似自然發生的場面或情節</span></span></span> elsewhere. Several fan accounts have since "
        "begun compiling every clip of the grandmother into a single highlight reel, turning a brief, "
        "unplanned moment into an ongoing thread of its own across both platforms.</p>"
    ),
    "summary_zh_html": (
        '<p>Twins「Sidetrack」尾場售罄演出的片段，本周在Threads及Instagram上廣泛流傳，然而最受矚目的一幕，'
        '卻與曲目本身關係不大。多個帖文聚焦於一位傳聞一連六晚均有到場的一百歲嫲嫲，掀起一片關於'
        '<span class="bwz">跨代追星</span>的溫馨留言，而這種現象在廣東歌組合身上實屬罕見。</p>'
        '<p>除了嫲嫲的片段，當晚意外安排的二度加演片段亦<span class="bwz">累積</span>數十萬觀看次數，不少'
        '網民讚賞二人願意打破緊湊的演出時間表。這些原汁原味的<span class="bwz">未經剪輯片段</span>，配上真摯'
        '的文字說明，令一場本已感性的演唱會，演變成一場關於懷舊、<span class="bwz">家庭維繫</span>及'
        '<span class="bwz">真實感</span>的網絡熱話，部分網民更形容，這種情感在其他經過<span class="bwz">刻意'
        '設計的流行文化場面</span>中已日漸罕見。</p>'
    ),
    "causes": [
        {
            "label": "A Centenarian Fan Bridging Three Generations of Twins' Fandom",
            "label_zh": "百歲歌迷跨越三代的Twins情懷",
            "text": (
                "The image of a 100-year-old fan attending every night challenges assumptions that Cantopop "
                "fandom belongs chiefly to one generation. For a Paper 2 essay, this invites discussion of "
                "how shared musical memory can draw grandparents and grandchildren closer, offering a rare "
                "point of common ground in households where generational tastes often diverge sharply."
            ),
            "text_zh": (
                "一位百歲歌迷連續六晚到場的畫面，挑戰了廣東歌歌迷主要屬於單一世代的既定印象。在卷二文章中，"
                "這可以引伸討論共同的音樂記憶，如何拉近祖孫兩代的距離，在世代口味往往南轅北轍的家庭中，提供"
                "罕有的共通話題。"
            ),
        },
        {
            "label": "Turning a Private Family Moment Into Concert Marketing Material",
            "label_zh": "將私人家庭時刻變成演唱會宣傳素材",
            "text": (
                "Once clips of the grandmother went viral, promoters and fan pages quickly reshared them as "
                "evidence of the show's emotional pull. A sharper angle for students is to question whether "
                "circulating a stranger's personal moment for publicity, even affectionately, blurs the line "
                "between organic fan reaction and deliberate marketing strategy."
            ),
            "text_zh": (
                "嫲嫲的片段爆紅後，宣傳方及歌迷專頁迅速將其轉發，視為演出感動人心的證據。對學生而言，更尖銳"
                "的角度是質疑：即使出於善意，將陌生人的私人時刻轉化為宣傳素材，是否模糊了自發歌迷反應與刻意"
                "行銷策略之間的界線。"
            ),
        },
        {
            "label": "Filming an Elderly Fan Without Clear Consent",
            "label_zh": "未經明確同意拍攝長者歌迷",
            "text": (
                "Little is known about whether the grandmother or her family consented to being filmed and "
                "shared so widely. This raises a genuine privacy concern: elderly concertgoers, who may be "
                "less familiar with how quickly online content spreads, can become unwitting subjects of "
                "viral attention without any real say in the matter."
            ),
            "text_zh": (
                "外界對於嫲嫲本人或其家人是否同意被拍攝並廣泛流傳，所知甚少。這帶出一個實在的私隱問題："
                "年長觀眾未必熟悉網絡內容傳播的速度，卻可能在毫無發言權的情況下，意外成為網絡熱話的主角。"
            ),
        },
        {
            "label": "Why a Feel-Good Clip Says Little About the Concert's Actual Quality",
            "label_zh": "一段窩心片段其實說明不了演出質素",
            "text": (
                "Sceptics point out that viral warmth says little about artistic merit: a touching clip of a "
                "devoted grandmother can spread regardless of whether the music itself broke new ground. For "
                "a more critical essay, students might argue that online virality rewards emotional "
                "packaging over substance, and that judging a concert by its most shareable moment risks "
                "overlooking everything else on stage."
            ),
            "text_zh": (
                "質疑者指出，片段帶來的溫馨感動，其實與演出本身的藝術水平關係不大：無論音樂有否突破，一段"
                "感人嫲嫲片段同樣可以瘋傳。較具批判性的寫作角度，可以指出網絡爆紅往往獎勵情感包裝多於內容"
                "本身，單憑最易被分享的一幕評價整場演出，恐怕會忽略舞台上其餘的一切。"
            ),
        },
    ],
    "vocab": [
        {"phrase": "trending clip", "zh": "熱門短片", "sample": "The trending clip of the grandmother drew far more shares than most promotional videos for the tour."},
        {"phrase": "reply thread", "zh": "回覆串", "sample": "The reply thread quickly filled with users sharing their own memories of attending concerts with grandparents."},
        {"phrase": "watch count", "zh": "觀看次數", "sample": "The watch count climbed past half a million within a single day of posting."},
        {"phrase": "fan-made edit", "zh": "歌迷自製剪輯", "sample": "Several fan-made edits spliced together every appearance of the grandmother across the six nights."},
        {"phrase": "heartwarming post", "zh": "窩心帖文", "sample": "A heartwarming post describing the grandmother's reaction to the encore was shared thousands of times."},
        {"phrase": "algorithmic boost", "zh": "演算法推送", "sample": "An algorithmic boost likely helped the clip reach users who had never followed the duo before."},
        {"phrase": "emotional resonance", "zh": "情感共鳴", "sample": "The clip's emotional resonance owed as much to its simplicity as to the concert itself."},
        {"phrase": "cross-generational reach", "zh": "跨代觸及率", "sample": "Marketers noted the unusual cross-generational reach of a clip that appealed equally to teenagers and grandparents."},
        {"phrase": "candid moment", "zh": "真情流露時刻", "sample": "The candid moment stood out precisely because it was never part of the official programme."},
        {"phrase": "informal consent", "zh": "非正式同意", "sample": "Questions lingered over whether informal consent was enough before sharing an elderly bystander's image so widely."},
    ],
    "phrases": [
        {"en": "what makes this clip travel so far is...", "zh": "這段片段之所以傳播得如此廣泛，原因在於...", "sample": "What makes this clip travel so far is its simplicity rather than any clever editing."},
        {"en": "beneath the warm reaction lies an uncomfortable question about...", "zh": "在溫馨反應背後，其實隱藏著一個令人不安的問題，關於...", "sample": "Beneath the warm reaction lies an uncomfortable question about consent and online visibility."},
        {"en": "virality here says more about... than about...", "zh": "這次爆紅，與其說反映...不如說反映...", "sample": "Virality here says more about collective nostalgia than about the concert's musical merit."},
        {"en": "it is worth pausing to ask who actually benefits when...", "zh": "值得停下來想想，當...時，究竟誰人真正得益", "sample": "It is worth pausing to ask who actually benefits when a private family moment turns into online content."},
        {"en": "this is less a story about... and more a story about...", "zh": "這與其說是一個關於...的故事，不如說是一個關於...的故事", "sample": "This is less a story about Cantopop and more a story about how families connect across generations."},
        {"en": "the speed of the spread outpaced...", "zh": "傳播的速度遠遠超過了...", "sample": "The speed of the spread outpaced any attempt to check whether those filmed had agreed to it."},
        {"en": "online affection, however genuine, does not excuse...", "zh": "網絡上的喜愛無論多真誠，也不能成為...的藉口", "sample": "Online affection, however genuine, does not excuse skipping basic questions about consent."},
        {"en": "such moments tend to flatten a more complicated reality into...", "zh": "這些時刻往往把更複雜的現實，簡化成...", "sample": "Such moments tend to flatten a more complicated reality into a single shareable image."},
        {"en": "it is tempting to celebrate this uncritically, but...", "zh": "人們很容易毫不批判地為此歡呼，但...", "sample": "It is tempting to celebrate this uncritically, but the ethics of filming bystanders deserve scrutiny."},
    ],
}]

OUT = "/home/user/hkdse-daily/data.json"
with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"exam_date": None, "articles": articles, "trends": trends}, f, ensure_ascii=False, indent=2)

print("Wrote", OUT)
import re
for i, a in enumerate(articles, 1):
    visible = re.sub(r'<span class="tip">.*?</span></span>', '', a["summary_html"], flags=re.S)
    visible = re.sub(r'<[^>]+>', ' ', visible)
    words = len(visible.split())
    bw = len(re.findall(r'<span class="bw">', a["summary_html"]))
    bwz = len(re.findall(r'<span class="bwz">', a["summary_zh_html"]))
    print(f"Article {i} [{a['category']}]: words={words} bw={bw} bwz={bwz} vocab={len(a['vocab'])} phrases={len(a['phrases'])}")
for t in trends:
    visible = re.sub(r'<span class="tip">.*?</span></span>', '', t["summary_html"], flags=re.S)
    visible = re.sub(r'<[^>]+>', ' ', visible)
    words = len(visible.split())
    bw = len(re.findall(r'<span class="bw">', t["summary_html"]))
    bwz = len(re.findall(r'<span class="bwz">', t["summary_zh_html"]))
    print(f"Trend: words={words} bw={bw} bwz={bwz} vocab={len(t['vocab'])} phrases={len(t['phrases'])} causes={len(t['causes'])}")
