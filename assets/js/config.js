/*
 * 生日站点的全部文案、照片和落款都在这里。
 * 修改后保存、刷新页面即可，不需要重新构建。
 * 文案里的 {momName} 会自动替换为上面的 momName，{sender} 会替换为 sender。
 */
window.BIRTHDAY_CONFIG = {
  site: {
    momName: "妈妈",
    sender: "爱你的孩子",
    title: "{momName}，生日快乐",
    description: "给妈妈的一封生日信：有花、有烛光，也有我一直没说够的爱。",
  },

  intro: {
    eyebrow: "A BIRTHDAY LETTER",
    title: "给{momName}的\n生日信",
    lead: "有些话，想在今天慢慢说给你听。",
    primary: "拆开这封信",
    quiet: "安静地打开",
    note: "随信附上一首小小的音乐盒",
    stamp: "生日快乐",
  },

  hero: {
    eyebrow: "FOR OUR DEAREST MOM",
    greeting: "亲爱的{momName}，",
    title: "生日快乐",
    lede: "愿往后的日子，有花有光，也有很多很多让你嘴角上扬的小事。",
    cta: "读一读我的心里话",
    note: "今天，换我们来宠你。",
    sticker: "岁岁欢喜 · 年年自在 ·",
    today: "Today is your day",
  },

  letter: {
    eyebrow: "A LETTER FOR YOU",
    title: "有些话，\n想慢慢说给你听",
    lead: "平常总不好意思说出口，今天想认真写下来。",
    greeting: "亲爱的{momName}：",
    paragraphs: [
      "小时候总觉得，你好像什么都会。饭菜的咸淡你尝一口就知道，我闯了祸、受了委屈，也总想先躲到你身后。那时候的我只顾着往前跑，很少回头看看你。",
      "后来我长大了，才发现你也会累，也会为小事发愁，也曾经是个爱漂亮、爱笑的小姑娘。只是「妈妈」这个称呼，让你把许多辛苦都藏进了那句「没事」里。",
      "谢谢你把我带到这个世界，又用那么多耐心，陪我长成现在的样子。你总说「我什么都不缺」，可你也值得被惦记、被偏爱，值得把喜欢的东西留给自己。",
      "所以今天，我不许别的愿。只愿你多为自己笑一笑，多做让自己开心的事。别总惦记着照顾我们，往后的日子，换我们来照顾你。",
    ],
    closing: "{momName}，生日快乐。愿你平安、健康，自在欢喜；愿你不只是今天快乐，而是天天都有值得开心的事。",
    signature: "{sender}",
    ps: "P.S. 今天不许操心，只管开心。",
  },

  memories: {
    eyebrow: "OUR LITTLE DAYS",
    title: "把平凡的日子，\n一张张收好",
    lead: "最珍贵的回忆，常常就藏在一顿饭、一盏灯里。",
    items: [
      {
        src: "assets/images/memory-kitchen.svg",
        alt: "暖色调插画：一桌冒着热气的家常饭",
        caption: "一桌热饭",
        note: "你把关心，都做进了一日三餐。",
      },
      {
        src: "assets/images/memory-lamp.svg",
        alt: "暖色调插画：窗边为晚归的人亮着的灯",
        caption: "一盏晚灯",
        note: "不管多晚，总有一盏灯在等我回家。",
      },
      {
        src: "assets/images/memory-walk.svg",
        alt: "暖色调插画：阳光下两个人并肩散步",
        caption: "一段慢路",
        note: "长大以后，想多陪你去看看风景。",
      },
      {
        src: "assets/images/memory-flowers.svg",
        alt: "暖色调插画：桌上一瓶盛开的鲜花",
        caption: "一束花开",
        note: "愿你眼里有光，日子有花。",
      },
    ],
  },

  wishes: {
    eyebrow: "FOUR LITTLE WISHES",
    title: "把祝福，\n藏进四张花笺",
    lead: "挑一张合眼缘的，轻轻翻开。",
    hint: "再点一下，还可以把花笺合上",
    items: [
      {
        title: "健康",
        en: "GOOD HEALTH",
        text: "愿你吃得香、睡得好，腿脚有劲，心情也轻快。身上的小毛病都识趣地绕道走。",
        tone: "rose",
      },
      {
        title: "欢喜",
        en: "EVERYDAY JOY",
        text: "愿你醒来有期待，出门遇好事，一想到我们，嘴角就忍不住往上扬。",
        tone: "gold",
      },
      {
        title: "自在",
        en: "BE YOURSELF",
        text: "愿你不被「应该」困住。想穿什么就穿什么，想去哪儿就去哪儿，先做自己，再做妈妈。",
        tone: "sage",
      },
      {
        title: "被爱",
        en: "LOVED ALWAYS",
        text: "愿你被我们笨拙又认真地爱着，永远有人惦记，有人偏袒，有人把你放在心尖上。",
        tone: "wine",
      },
    ],
  },

  cake: {
    eyebrow: "MAKE A WISH",
    title: "来，许个愿吧",
    lead: "点一点烛火，把愿望悄悄告诉今天。",
    hint: "愿望说出来就不灵了，所以蜡烛替你保密。",
    blowLabel: "轻轻吹灭蜡烛",
    relightLabel: "再点一次，点亮烛火",
    doneHint: "烛火已经听见啦，再点一次可以重新许愿。",
    messageTitle: "愿望已经收好啦",
    message: "从今天起，好事会一件一件来。你只管开心，剩下的交给时间。",
  },

  promises: {
    eyebrow: "PROMISES, NOT JUST TODAY",
    title: "爱不只在今天，\n也在往后的每一天",
    lead: "四张没有期限的陪伴券，请你慢慢用。",
    hint: "轻点卡片，把这份承诺收下",
    stamp: "收下啦",
    items: [
      {
        title: "包一顿你爱吃的饭",
        text: "这次换我掌勺，你只管坐着等。",
        expiry: "永久有效",
      },
      {
        title: "陪你去想去的地方",
        text: "慢慢走，不赶时间，听你讲一路的话。",
        expiry: "永久有效",
      },
      {
        title: "做你最耐心的听众",
        text: "放下手机，认真听你说说最近的事。",
        expiry: "永久有效",
      },
      {
        title: "给你一个大大的\n拥抱",
        text: "像小时候你抱我那样，抱久一点。",
        expiry: "永久有效",
      },
    ],
  },

  closing: {
    eyebrow: "HAPPY BIRTHDAY, MOM",
    title: "{momName}，生日快乐",
    text: "愿你岁岁常欢愉，万事皆胜意。\n更愿你一直被爱，不只是今天。",
    shareLabel: "把这份心意分享给家人",
    replayLabel: "再拆一次信",
    shareText: "给妈妈的生日信，愿她岁岁欢喜。",
  },

  footer: {
    text: "写给{momName} · 落款是{sender} · 每一天都算数",
  },
};
