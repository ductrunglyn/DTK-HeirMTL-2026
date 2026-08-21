# transmtl/ — mo hinh HOC SINH cua TransMTL-FKD
"""
Goi TransMTL: kien truc da nhiem (tom tat + tu khoa) va toan bo thanh phan
huan luyen/danh gia. DA GO toan bo OntoKG (B1 muc KL-1).

Module:
  model        — TransformerMTL (Encoder/Decoder, MMoE, Copy, CRF)
  train        — train_model(), train_one_epoch(), validate()
  tester       — run_test() danh gia ROUGE + keyphrase
  data         — MultiTaskDataset, get_loaders_presplit()
  preprocessing— FastText embedding, BPE, BIOES, ids<->text
  losses       — ham mat mat + tien ich huan luyen
  evaluation   — chi so keyphrase / ROUGE

Phan chung cat dac trung nam o goi rieng: fkd/
"""
