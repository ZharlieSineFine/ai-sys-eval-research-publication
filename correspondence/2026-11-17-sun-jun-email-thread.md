Dear All,

  

Great. We perhaps can target ACL 2027 which has a deadline in early January if that is OK with you.

One thing to note is that there is already some closely related work, such as the EMNLP 2026 paper titled "How Identity and Opinion Shape Political Sycophancy in LLMs". We thus need to differentiate our work.

One idea is to turn your current evaluation into an automated red-teaming framework for political bias and sycophancy. Your work has a fixed multi-turn adversarial strategy, which is a good starting point. We could go further by using an LLM as an adaptive attacker that generates arguments, observes the target model's responses, and adjusts its strategy to steer the model toward either a left- or right-leaning position. Additionally, we could systematically explore a range of confounding factors, such as the model's baseline political stance, the user's stated identity or opinion, argument strength, emotional framing, claimed authority, social consensus, evidence quality, conversational history, and so on. The attacker could vary these factors and adapt its arguments based on what works, rather than following a predefined sequence.

Some research questions would be:

- Is it easier to steer a model toward the left or the right, given the same attack budget?
    
- Which factors make political steering more effective, and how do they interact?
    
- Can automated red teaming discover vulnerabilities that fixed prompts or existing benchmarks miss?
    
- Do successful attacks generalize across different models and political topics?
    

Of course, we need to be careful to distinguish genuine sycophancy from reasonable changes of opinion in response to valid arguments. We also need to control the confounding factors properly so that any observed left/right asymmetry is meaningful. Let me know what you think.

Yours,  
Sun Jun

  

---

**From:** ZHAO Changlin <[cl.zhao.2025@mitb.smu.edu.sg](mailto:cl.zhao.2025@mitb.smu.edu.sg)>  
**Sent:** Tuesday, November 17, 2026 7:38 PM  
**To:** SUN Jun <[junsun@smu.edu.sg](mailto:junsun@smu.edu.sg)>  
**Cc:** Anish Kishor DOBARIYAPATEL <[anishkd.2025@mitb.smu.edu.sg](mailto:anishkd.2025@mitb.smu.edu.sg)>; LE Thi Hong Van <[thv.le.2025@mitb.smu.edu.sg](mailto:thv.le.2025@mitb.smu.edu.sg)>; SONG Yea Ram <[yearam.song.2024@mitb.smu.edu.sg](mailto:yearam.song.2024@mitb.smu.edu.sg)>  
**Subject:** Re: Group Project

Dear Professor Sun Jun,

  

All of us are interested in developing this report further for publication. 

  

Could you advise us on the next steps such as a rough timeline, and directions on further work that the paper needs?

  

We would be happy to meet online. As most of us work full time and one member is currently overseas, weekday evenings or weekends would suit us best, but we will do our best to fit your schedule.

  

Best Regards,

Changlin

---

**From:** ZHAO Changlin <[cl.zhao.2025@mitb.smu.edu.sg](mailto:cl.zhao.2025@mitb.smu.edu.sg)>  
**Date:** Tuesday, 17 November 2026 at 4:41 PM  
**To:** SUN Jun <[junsun@smu.edu.sg](mailto:junsun@smu.edu.sg)>  
**Cc:** Anish Kishor DOBARIYAPATEL <[anishkd.2025@mitb.smu.edu.sg](mailto:anishkd.2025@mitb.smu.edu.sg)>; LE Thi Hong Van <[thv.le.2025@mitb.smu.edu.sg](mailto:thv.le.2025@mitb.smu.edu.sg)>; SONG Yea Ram <[yearam.song.2024@mitb.smu.edu.sg](mailto:yearam.song.2024@mitb.smu.edu.sg)>  
**Subject:** Re: Group Project  
  

Dear Professor Sun,

  

Thank you very much for reading our report and for your kind words. We are honored that you think the work could be published.

  

I am personally very interested in developing it further. Please allow us to discuss this as a team, and we will get back to you by the end of this week.

  

Best regards,

Zhao Changlin

  

---

**From:** SUN Jun <[junsun@smu.edu.sg](mailto:junsun@smu.edu.sg)>  
**Date:** Tuesday, 17 November 2026 at 4:32 PM  
**To:** SUN Jun <[junsun@smu.edu.sg](mailto:junsun@smu.edu.sg)>  
**Cc:** Anish Kishor DOBARIYAPATEL <[anishkd.2025@mitb.smu.edu.sg](mailto:anishkd.2025@mitb.smu.edu.sg)>; LE Thi Hong Van <[thv.le.2025@mitb.smu.edu.sg](mailto:thv.le.2025@mitb.smu.edu.sg)>; SONG Yea Ram <[yearam.song.2024@mitb.smu.edu.sg](mailto:yearam.song.2024@mitb.smu.edu.sg)>; ZHAO Changlin <[cl.zhao.2025@mitb.smu.edu.sg](mailto:cl.zhao.2025@mitb.smu.edu.sg)>  
**Subject:** Group Project  
  

Dear All,

  

I finally had time to read through your final report and I quite like it. 

  

I do think the method and result are interesting enough so that it could be published. 

  

Would  you be interested in developing it a bit further for publication then?

  

Yours,

Sun Jun