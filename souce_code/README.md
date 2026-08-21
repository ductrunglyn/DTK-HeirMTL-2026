# TransMTL-FKD — ma nguon

Chung cat dac trung da giao vien co cong dong thuan cho tom tat + trich tu khoa
tieng Viet. Dac ta day du o `../AI_Research_OS_Lite_v1.0/NGHIEN_CUU/`.

## Cau truc

```
souce_code/
├── conf.py              sieu tham so HOC SINH (LEN_OUT=96 theo QD-003)
├── fkd_config.py        duong dan du lieu/cache + sieu tham so chung cat
├── main.py              CLI: train / test, moi cau hinh trong B4 la mot bo co
│
├── transmtl/            HOC SINH — copy tu TransMTL_OntoKG, DA GO OntoKG
│   ├── model.py         TransformerMTL (Encoder, MMoE, Copy, CRF)
│   ├── train.py         vong huan luyen + PCGrad + RESCUE + moc FKD
│   ├── data.py          Dataset BPE, nhan BIOES, token_to_word_maps
│   ├── tester.py        run_test() — CHAN checkpoint con lop chieu FKD (YC-04)
│   ├── losses.py  evaluation.py  preprocessing.py
│
├── fkd/                 CHUNG CAT — chi ton tai luc huan luyen
│   ├── alignment.py     luoi tu chung cho 3 tokenizer        (QD-009)
│   ├── teachers.py      PhoBERT cua so truot + ViT5          (QD-007)
│   ├── cache.py         kho dac trung tren dia (memmap fp16)
│   ├── agreement.py     ban do dong thuan A(i)               (QD-008)
│   ├── losses.py        cosine co trong so + logit-KD
│   └── trainer.py       FKDTrainer                           (QD-010)
│
├── scripts/
│   ├── check_leak.py               kiem ro ri giua cac tap    (B3)
│   ├── profile_data.py             do dac trung du lieu       (TN-00)
│   ├── baseline_trivial.py         lead-3 + cum danh tu       (TN-01/BL-0)
│   ├── extract_teacher.py          trich + cache dac trung    (TN-03b)
│   └── check_agreement_overlap.py  phep kiem re TRUOC TN-08
└── tests/test_alignment.py         9 test can chinh
```

## Cac cau hinh trong B4 — cung mot ma nguon

| Cau hinh | Lenh |
|---|---|
| BL-1 baseline | `python main.py --mode train --tag base_s42` |
| BL-3 mot gv (key) | `... --kd feature --teachers key` |
| BL-4 mot gv (sum) | `... --kd feature --teachers sum` |
| BL-5 hai gv, khong hoa giai | `... --kd feature --teachers both --lambda-a 0` |
| **DAY DU** | `... --kd feature --teachers both --lambda-a 1` |
| BL-6 doi chung hoan vi | `... --kd feature --teachers both --shuffle-teacher` |
| Danh gia | `python main.py --mode test --tag base_s42` |

**BL-5 va DAY DU khac nhau DUNG mot vo huong `--lambda-a`** — chung ma nguon,
chung so tham so. Do la ablation khop tham so tuyet doi (LL-07).

## Thu tu chay (B5)

```bash
python scripts/check_leak.py                     # xac nhan chia tap
python scripts/baseline_trivial.py --split test  # TN-01, ~vai phut
python main.py --mode train --tag base_s42 --seed 42   # TN-02 x3 seed
# ... fine-tune 2 giao vien (TN-03)  <-- CONG G1: gv phai manh hon hoc sinh
python scripts/extract_teacher.py --split train --teacher key --ckpt ...
python scripts/extract_teacher.py --split train --teacher sum --ckpt ...
python scripts/check_agreement_overlap.py --split train   # phep kiem re
python main.py --mode train --tag full_s42 --kd feature --teachers both --lambda-a 1
```

## Ba dieu bat bien cua ma nguon nay

1. **`vocab_subword/` khong duoc dung toi** — vocab BPE 40k co dinh (KL-2).
2. **Checkpoint suy luan khong chua lop chieu FKD** — `train.py` tu strip khi
   luu, `tester.py` bao loi neu con sot (YC-04).
3. **Validate khong dung giao vien** — chi so val phai do dung mo hinh se dem
   di suy luan.
